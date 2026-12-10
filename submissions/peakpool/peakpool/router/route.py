"""The routing pipeline: one request in, one Decision out, with the reason it went where it went.

Order: intake, own capacity, kritiek (#21), eligible nodes, node choice, slot claim (#26; a rejected
claim tries the next node), no room in the network (#24). Simulated data only.

A request is never dropped. It waits in the home queue, or, when home cannot run its model, on the
waiting list at the home gateway. The waiting list is routed again whenever the clock moves.

Displacement (#25): whenever the clock moves, the owner's queued intern and openbaar work is routed
again too, so it moves out when the network has room and the freed home GPUs run its bijzonder work.
Running work never moves.

The log gets one line per request with its final decision: when the request is refused, or when it
has run (see peakpool/log.py). A request that waited and then ran at home is logged as local.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Protocol

from peakpool import log
from peakpool.contract import Decision, LogRecord, Request
from peakpool.plugins import urgency
from peakpool.plugins.capacity import NodeStatus
from peakpool.plugins.rules import Rules
from peakpool.router.choose_node import choose_node, hosts, run_s
from peakpool.router.eligible_nodes import eligible_nodes
from peakpool.router.fallback import external_node
from peakpool.router.home_queue import HomeQueue, Job, advance, home_wait_s, start, status_of
from peakpool.router.intake import intake
from peakpool.router.own_capacity import own_capacity
from peakpool.router.slot_claim import claim_slot

Pending = tuple[Request, str, str]  # request, size class, model reason (from intake)
DISPLACEABLE = ("intern", "openbaar")  # process-logic.md, at the receiving node: displacement


class Remote(Protocol):
    """Nodes of other organisations, reached through their gateways (peakpool/gateway)."""

    def statuses(self, now: datetime) -> dict[str, NodeStatus]: ...

    def claim(self, job: Job, node_id: str) -> tuple[bool, str]: ...


@dataclass
class State:
    day: datetime  # midnight of the simulated day; request.arrival_s counts from here
    queues: dict[str, HomeQueue] = field(default_factory=dict)  # one per node id run in this process
    waiting: list[Pending] = field(default_factory=list)  # requests whose home can't run their model
    clock_s: float = 0.0
    log: list[LogRecord] = field(default_factory=list)
    remote: Remote | None = None  # None: every node runs in this process (simulation, tests)


def new_state(
    rules: Rules, day: datetime, nodes: list[str] | None = None, remote: Remote | None = None
) -> State:
    return State(day, {node_id: HomeQueue() for node_id in nodes or rules.nodes}, remote=remote)


def move_clock(state: State, rules: Rules, to_s: float) -> None:
    for node_id, queue in state.queues.items():
        done_before = len(queue.done)
        advance(queue, rules.nodes[node_id], rules, state.clock_s, to_s)
        finished = [job for job in queue.done[done_before:] if job.decision]  # not hand-made test jobs
        state.log += [log.ran(job, node_id, rules, state.day) for job in finished]
    state.clock_s = max(state.clock_s, to_s)


def route(
    request: Request, gateway_org: str, rules: Rules, state: State, federation: bool = True
) -> Decision:
    """Route a new request; first, if the clock moved, the waiting list too, all in queue order.

    federation=False keeps all work at home: the "before" picture for the simulation.
    """
    taken = intake(request, gateway_org)
    if isinstance(taken, Decision):
        return refuse(request, taken.reason, rules, state)
    request, size_class, model_reason = taken

    org = request.requesting_org
    if request.urgency == "kritiek" and not any(n.owner == org for n in rules.nodes.values()):
        return refuse(
            request,
            f"{org} has no node of its own (start mode). In start mode a participant keeps its kritiek work "
            "outside the network (governance.md), so the network does not route this request.",
            rules,
            state,
        )

    todo = [(request, size_class, model_reason)]
    if request.arrival_s > state.clock_s:  # time passed, so GPUs may have come free
        move_clock(state, rules, request.arrival_s)
        moved = shareable_queued(state, rules)
        todo, state.waiting = moved + state.waiting + todo, []
        return route_in_order(todo, rules, state, federation, moved)[request.id]
    return route_in_order(todo, rules, state, federation)[request.id]


def refuse(request: Request, reason: str, rules: Rules, state: State) -> Decision:
    now = state.day + timedelta(seconds=max(state.clock_s, request.arrival_s))
    state.log.append(log.refused(request, reason, rules, now))
    return Decision("refused", reason)


def route_waiting(state: State, rules: Rules, federation: bool = True) -> None:
    """Route the waiting list again, e.g. after move_clock with no new request."""
    moved = shareable_queued(state, rules)
    todo, state.waiting = moved + state.waiting, []
    route_in_order(todo, rules, state, federation, moved)


def shareable_queued(state: State, rules: Rules) -> list[Pending]:
    """Take the owners' queued intern and openbaar work out of their home queues, to route it again.

    TODO(review #25): moved work may go to the owner's external provider (step 7). We assume the owner's
    procurement decision for that request still holds when it moves later; governance.md does not say.
    """
    taken = []
    for node_id, queue in state.queues.items():
        owner = rules.nodes[node_id].owner
        for job in list(queue.queued):
            request = job.request
            if job.decision and request.requesting_org == owner and request.data_class in DISPLACEABLE:
                queue.queued.remove(job)
                taken.append((request, job.size_class, job.model_reason))
    return taken


def route_in_order(
    todo: list[Pending], rules: Rules, state: State, federation: bool, moved: list[Pending] = ()
) -> dict[str, Decision]:
    """Place each request in queue order. moved: work taken out of a home queue (displacement)."""
    moved_ids = {request.id for request, *_ in moved}
    by_id = {pending[0].id: pending for pending in todo}
    ordered = urgency.queue_order([request for request, *_ in todo], rules)
    decisions = {}
    for r in ordered:
        decision = place(*by_id[r.id], rules, state, federation)
        if r.id in moved_ids and decision.outcome in ("federated", "external"):
            decision.reason = f"moved out of the home queue (displacement); {decision.reason}"
        decisions[r.id] = decision
    return decisions


def place(
    request: Request, size_class: str, model_reason: str, rules: Rules, state: State, federation: bool
) -> Decision:
    now = state.day + timedelta(seconds=state.clock_s)
    status = {n: status_of(q, rules.nodes[n], now) for n, q in state.queues.items()}
    if state.remote:
        status |= state.remote.statuses(now)
    home = next(n for n in rules.nodes.values() if n.owner == request.requesting_org)

    def job(node_id: str, final: Decision) -> Job:
        return Job(
            request,
            run_s(request, size_class, node_id, rules),
            decision=final,
            size_class=size_class,
            model_reason=model_reason,
        )

    def claim(decision: Decision) -> None:  # home node or external provider: no slot claim
        start(state.queues[decision.node], job(decision.node, decision), state.clock_s)

    def wait_inside(reason: str, rejected: list[tuple[str, str]]) -> Decision:
        if hosts(home.id, size_class, rules):
            final = Decision(
                "local", f"{reason}; waited in the home queue, then ran at home", home.id, rejected
            )
            state.queues[home.id].queued.append(job(home.id, final))
            return Decision("wait", f"{reason}; waits in the home queue", rejected=rejected)
        state.waiting.append((request, size_class, model_reason))
        return Decision(
            "wait", f"{reason}; waits at the home gateway for room in the network", rejected=rejected
        )

    decision = own_capacity(request, size_class, rules, status)
    if decision:
        claim(decision)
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
    while eligible:  # a rejected slot claim falls back to the next node
        wait_s = home_wait_s(request, state.queues[home.id], home, rules)
        decision = choose_node(request, size_class, eligible, wait_s, rules)
        if decision is None:
            return wait_inside("every eligible node is over the max price", rejected)
        if decision.outcome == "wait":
            return wait_inside(decision.reason, rejected)
        decision.reason, decision.rejected = exception + decision.reason, rejected
        node = decision.node
        if node in state.queues:
            accepted, reason = claim_slot(
                job(node, decision), node, state.queues[node], rules, now, state.clock_s
            )
        else:
            accepted, reason = state.remote.claim(job(node, decision), node)
        if accepted:
            return decision
        rejected.append((decision.node, reason))
        eligible.remove(decision.node)

    provider, reason, external_rejected = external_node(request, size_class, rules, status)
    rejected += external_rejected
    if provider:
        decision = Decision(
            "external", f"{exception}no eligible network node; {reason}", node=provider, rejected=rejected
        )
        claim(decision)
        return decision

    return wait_inside("no room in the network", rejected)
