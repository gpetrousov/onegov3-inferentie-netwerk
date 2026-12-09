"""The work at one node: jobs running on its GPUs and jobs queued for them. One GPU per job.

Every node has one HomeQueue: it is its owner's home queue, and guest work runs in it too. The queue is
the only node state the router keeps; route() turns it into a NodeStatus for the rule checks.
"""

from dataclasses import dataclass, field
from datetime import datetime

from peakpool.contract import Decision, Node, Request
from peakpool.plugins import urgency
from peakpool.plugins.capacity import NodeStatus
from peakpool.plugins.rules import Rules


@dataclass
class Job:
    request: Request
    run_s: float  # seconds on one GPU of this node
    remaining_s: float = 0.0
    started_s: float | None = None
    # For the log line, written when the job is done: the final decision and the model choice.
    decision: Decision | None = None
    size_class: str = ""
    model_reason: str = ""


@dataclass
class HomeQueue:
    running: list[Job] = field(default_factory=list)
    queued: list[Job] = field(default_factory=list)
    done: list[Job] = field(default_factory=list)


def usable_gpus(request: Request, node: Node, rules: Rules) -> int:
    """Only kritiek work may use the kritiek reserve."""
    if request.urgency == "kritiek":
        return node.gpus
    return node.gpus - rules.node_rules[node.id].reserve_gpus


def home_wait_s(request: Request, queue: HomeQueue, node: Node, rules: Rules) -> float:
    """Estimated wait for a GPU: (work still running + queued work ahead) / usable GPUs.

    "Ahead" follows queue_order: urgency first, then arrival. Assumes the work spreads evenly over the GPUs.
    """
    order = urgency.queue_order([job.request for job in queue.queued] + [request], rules)
    ahead = {r.id for r in order[: order.index(request)]}
    work = sum(job.remaining_s for job in queue.running)
    work += sum(job.run_s for job in queue.queued if job.request.id in ahead)
    return work / usable_gpus(request, node, rules)


def start(queue: HomeQueue, job: Job, now_s: float) -> None:
    job.started_s, job.remaining_s = now_s, job.run_s
    queue.running.append(job)


def start_queued(queue: HomeQueue, node: Node, rules: Rules, now_s: float) -> None:
    """Start queued jobs in queue order while a GPU they may use is free."""
    order = urgency.queue_order([job.request for job in queue.queued], rules)
    by_id = {job.request.id: job for job in queue.queued}
    for request in order:
        if len(queue.running) >= usable_gpus(request, node, rules):
            break
        job = by_id[request.id]
        queue.queued.remove(job)
        start(queue, job, now_s)


def advance(queue: HomeQueue, node: Node, rules: Rules, from_s: float, to_s: float) -> None:
    """Let time pass: running jobs finish, queued jobs take the GPUs they free."""
    now_s = from_s
    start_queued(queue, node, rules, now_s)
    while queue.running:
        step = min(job.remaining_s for job in queue.running)
        if now_s + step > to_s:
            break
        now_s += step
        for job in queue.running:
            job.remaining_s -= step
        queue.done += [job for job in queue.running if job.remaining_s <= 1e-9]
        queue.running = [job for job in queue.running if job.remaining_s > 1e-9]
        start_queued(queue, node, rules, now_s)
    for job in queue.running:
        job.remaining_s -= to_s - now_s


def status_of(queue: HomeQueue, node: Node, now: datetime) -> NodeStatus:
    guests = [job.request for job in queue.running if job.request.requesting_org != node.owner]
    return NodeStatus(
        now,
        free_gpus=node.gpus - len(queue.running),
        guest_gpus_in_use=len(guests),
        kritiek_guest_gpus_in_use=sum(1 for r in guests if r.urgency == "kritiek"),
        own_kritiek_waiting=sum(1 for job in queue.queued if job.request.urgency == "kritiek"),
    )
