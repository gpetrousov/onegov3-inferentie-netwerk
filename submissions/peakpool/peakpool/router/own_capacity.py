"""Routing step 2, own capacity first: run at home when a home node hosts the model size and has a free GPU.

Home means the requesting organisation's own nodes, not those of its legal person (conservative until the
lawyers confirm otherwise). Every request needs one GPU, as in plugins/capacity.py.
"""

from peakpool.contract import Decision, Request
from peakpool.plugins import models
from peakpool.plugins.capacity import NodeStatus
from peakpool.plugins.rules import Rules


def own_capacity(
    request: Request, size_class: str, rules: Rules, status: dict[str, NodeStatus]
) -> Decision | None:
    """Return a local Decision if a home node has room, or None to pass the request on."""
    for node in rules.nodes.values():
        if node.owner != request.requesting_org:
            continue
        if models.check(request, node, rules, size_class)[0] != "allow":
            continue

        # The critical reserve stays free for the owner's own criical work.
        free = status[node.id].free_gpus
        if request.urgency != "kritiek":
            free -= rules.node_rules[node.id].reserve_gpus

        if free >= 1:
            return Decision(
                "local", f"own node {node.id} has {free} free GPU(s) for a {size_class} model", node=node.id
            )
    return None
