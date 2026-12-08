"""Routing step: which other government nodes may take the request, and why the rest may not.

Runs after own capacity: home nodes are skipped (step 2 handles them), and so are external providers
(the no-room fallback handles them). Every other node goes through plugins/eligibility.py, the rule checks
in fixed order.
"""

from peakpool.contract import Request
from peakpool.plugins import eligibility
from peakpool.plugins.capacity import NodeStatus
from peakpool.plugins.rules import Rules


def eligible_nodes(
    request: Request, size_class: str, rules: Rules, status: dict[str, NodeStatus]
) -> tuple[list[str], list[tuple[str, str]]]:
    """Return (eligible node ids, rejected (node id, reason) pairs)."""
    eligible, rejected = [], []
    for node in rules.nodes.values():
        if node.owner == request.requesting_org or node.kind != "overheid":
            continue
        outcome, reason = eligibility.check(request, node, rules, size_class, status[node.id])
        if outcome == "allow":
            eligible.append(node.id)
        else:
            rejected.append((node.id, reason))
    return eligible, rejected
