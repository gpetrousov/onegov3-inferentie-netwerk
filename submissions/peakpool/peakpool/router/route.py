"""The routing pipeline: one request in, one Decision out, with the reason it went where it went.

Order: intake, own capacity, kritiek (#21), eligible nodes, node choice, slot claim (#26),
no room in the network (#24); displacement (#25) after placement; log record (#18). Simulated data only.

A request is never dropped. It waits in the home queue, or, when home cannot run its model, on the
waiting list at the home gateway. The waiting list is routed again whenever the clock moves.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta

from peakpool.contract import Decision, Request
from peakpool.plugins import urgency
from peakpool.plugins.rules import Rules
from peakpool.router.choose_node import choose_node, hosts, run_s
from peakpool.router.eligible_nodes import eligible_nodes
from peakpool.router.fallback import external_node
from peakpool.router.home_queue import HomeQueue, Job, advance, home_wait_s, start, status_of
from peakpool.router.intake import intake
from peakpool.router.own_capacity import own_capacity


@dataclass
class State:
    day: datetime  # midnight of the simulated day; request.arrival_s counts from here
    queues: dict[str, HomeQueue] = field(default_factory=dict)  # one per node id
    waiting: list[tuple[Request, str]] = field(default_factory=list)  # (request, size class) home can't run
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
    """Route a new request; first, if the clock moved, the waiting list too, all in queue order.

    federation=False keeps all work at home: the "before" picture for the simulation.
    """
    taken = intake(request, gateway_org)
    if isinstance(taken, Decision):
        return taken
    request, size_class, _ = taken

    org = request.requesting_org
    if request.urgency == "kritiek" and not any(n.owner == org for n in rules.nodes.values()):
        return Decision(
            "refused",
            f"{org} has no node of its own (start mode). In start mode a participant keeps its kritiek work "
            "outside the network (governance.md), so the network does not route this request.",
        )

    todo = [(request, size_class)]
    if request.arrival_s > state.clock_s:  # time passed, so GPUs may have come free
        move_clock(state, rules, request.arrival_s)
        todo, state.waiting = state.waiting + todo, []
    return route_in_order(todo, rules, state, federation)[request.id]


def route_waiting(state: State, rules: Rules, federation: bool = True) -> None:
    """Route the waiting list again, e.g. after move_clock with no new request."""
    todo, state.waiting = state.waiting, []
    route_in_order(todo, rules, state, federation)


def route_in_order(
    todo: list[tuple[Request, str]], rules: Rules, state: State, federation: bool
) -> dict[str, Decision]:
    size_of = {request.id: size_class for request, size_class in todo}
    ordered = urgency.queue_order([request for request, _ in todo], rules)
    # TODO #18: a waiting-list request placed here gets its log record with its final placement.
    return {r.id: place(r, size_of[r.id], rules, state, federation) for r in ordered}


def place(request: Request, size_class: str, rules: Rules, state: State, federation: bool) -> Decision:
    now = state.day + timedelta(seconds=state.clock_s)
    status = {n: status_of(q, rules.nodes[n], now) for n, q in state.queues.items()}
    home = next(n for n in rules.nodes.values() if n.owner == request.requesting_org)

    def claim(node_id: str) -> None:  # stand-in for the slot claim (#26)
        start(state.queues[node_id], Job(request, run_s(request, size_class, node_id, rules)), state.clock_s)

    def wait_inside(reason: str, rejected: list[tuple[str, str]]) -> Decision:
        if hosts(home.id, size_class, rules):
            state.queues[home.id].queued.append(Job(request, run_s(request, size_class, home.id, rules)))
            return Decision("wait", f"{reason}; waits in the home queue", rejected=rejected)
        state.waiting.append((request, size_class))
        return Decision(
            "wait", f"{reason}; waits at the home gateway for room in the network", rejected=rejected
        )

    decision = own_capacity(request, size_class, rules, status)
    if decision:
        claim(decision.node)
        return decision

    exception = ""  # emergency mode is described, not built
    if request.urgency == "kritiek":
        may_leave, reason = urgency.kritiek_may_leave(request, size_class, rules)
        if not may_leave:
            return wait_inside(reason, [])
        exception = f"{reason}; "

    if not federation:
        return wait_inside("federation off", [])

    eligible, rejected = eligible_nodes(request, size_class, rules, status)
    if eligible:
        wait_s = home_wait_s(request, state.queues[home.id], home, rules)
        decision = choose_node(request, size_class, eligible, wait_s, rules)
        if decision is None:
            return wait_inside("every eligible node is over the max price", rejected)
        if decision.outcome == "wait":
            return wait_inside(decision.reason, rejected)
        claim(decision.node)
        decision.reason, decision.rejected = exception + decision.reason, rejected
        return decision

    provider, reason, external_rejected = external_node(request, size_class, rules, status)
    rejected += external_rejected
    if provider:
        claim(provider)
        return Decision(
            "external", f"{exception}no eligible network node; {reason}", node=provider, rejected=rejected
        )

    # TODO #25: displacement after placement. TODO #18: write the log record.
    return wait_inside("no room in the network", rejected)
