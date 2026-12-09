"""The routing pipeline: one request in, one Decision out, with the reason it went where it went.

Order: intake, own capacity, kritiek (#21), eligible nodes, node choice, slot claim (#26),
no-room fallback (#24); displacement (#25) after placement; log record (#18). Simulated data only.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta

from peakpool.contract import Decision, Request
from peakpool.plugins.rules import Rules
from peakpool.router.choose_node import choose_node, hosts, run_s
from peakpool.router.eligible_nodes import eligible_nodes
from peakpool.router.home_queue import HomeQueue, Job, advance, home_wait_s, start, status_of
from peakpool.router.intake import intake
from peakpool.router.own_capacity import own_capacity


@dataclass
class State:
    day: datetime  # midnight of the simulated day; request.arrival_s counts from here
    queues: dict[str, HomeQueue] = field(default_factory=dict)  # one per node id
    clock_s: float = 0.0


def new_state(rules: Rules, day: datetime) -> State:
    return State(day, {node_id: HomeQueue() for node_id in rules.nodes})


def move_clock(state: State, rules: Rules, to_s: float) -> None:
    for node_id, queue in state.queues.items():
        advance(queue, rules.nodes[node_id], rules, state.clock_s, to_s)
    state.clock_s = max(state.clock_s, to_s)


def route(
    request: Request, gateway_org: str, rules: Rules, state: State, federation: bool = True
) -> Decision:
    """federation=False keeps all work at home: the "before" picture for the simulation."""
    taken = intake(request, gateway_org)
    if isinstance(taken, Decision):
        return taken
    request, size_class, _ = taken

    move_clock(state, rules, request.arrival_s)
    now = state.day + timedelta(seconds=state.clock_s)
    status = {n: status_of(q, rules.nodes[n], now) for n, q in state.queues.items()}

    def place(node_id: str) -> None:  # stand-in for the slot claim (#26)
        start(state.queues[node_id], Job(request, run_s(request, size_class, node_id, rules)), state.clock_s)

    decision = own_capacity(request, size_class, rules, status)
    if decision:
        place(decision.node)
        return decision

    # TODO #21: kritiek without room at home.

    eligible, rejected = eligible_nodes(request, size_class, rules, status) if federation else ([], [])
    home = next(n for n in rules.nodes.values() if n.owner == request.requesting_org)
    queue = state.queues[home.id]
    decision = choose_node(request, size_class, eligible, home_wait_s(request, queue, home, rules), rules)

    if decision and decision.outcome == "federated":
        place(decision.node)
    elif hosts(home.id, size_class, rules):
        if decision is None:  # TODO #24: no-room fallback
            decision = Decision("wait", "no eligible node; waits at home")
        queue.queued.append(Job(request, run_s(request, size_class, home.id, rules)))
    else:  # TODO #24: no-room fallback
        decision = Decision("wait", f"no node can run a {size_class} model now; not queued")
    decision.rejected = rejected

    # TODO #25: displacement after placement. TODO #18: write the log record.
    return decision
