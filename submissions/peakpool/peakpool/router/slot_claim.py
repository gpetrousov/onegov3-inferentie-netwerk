"""Routing step: claim a slot at the receiving node before the work is sent (governance.md, step 6).

A simple yes/no: the receiving node checks the claim against its own current state, within the capacity
it opened to the network and its reserve windows (plugins/capacity.py). Yes starts the job there; no sends
the router to the next node. Publishing slots in advance is described, not built. External providers are
not claimed: we assume they always have capacity. Simulated data only.
"""

from datetime import datetime

from peakpool.plugins import capacity
from peakpool.plugins.rules import Rules
from peakpool.router.home_queue import HomeQueue, Job, start, status_of


def claim_slot(job: Job, node_id: str, queue: HomeQueue, rules: Rules, now: datetime, now_s: float):
    """Return (accepted, reason). An accepted job starts on the node right away."""
    node = rules.nodes[node_id]
    verdict, reason = capacity.check(job.request, node, rules, status_of(queue, node, now))
    if verdict != "allow":
        return False, f"slot claim rejected: {reason}"
    start(queue, job, now_s)
    return True, reason
