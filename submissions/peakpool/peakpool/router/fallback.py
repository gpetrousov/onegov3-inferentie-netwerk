"""Routing step, no room in the network: an external provider, or nothing (the request then waits inside).

governance.md step 7: an external provider only under the requester's own procurement contract, only for
openbaar and intern data, only with the five data conditions (plugins/external.py). The provider must also
take the tier (research sites take batch only) and host the model. We assume an external provider always
has capacity, so there is no free-GPU check and no slot claim. Simulated data only.
"""

from peakpool.contract import Node, Request
from peakpool.plugins import external, models, urgency
from peakpool.plugins.capacity import NodeStatus
from peakpool.plugins.rules import Rules


def external_node(
    request: Request, size_class: str, rules: Rules, status: dict[str, NodeStatus]
) -> tuple[str | None, str, list[tuple[str, str]]]:
    """Return (provider id or None, reason, rejected (provider id, reason) pairs)."""
    rejected = []
    for node in rules.nodes.values():
        if rules.node_rules[node.id].kind not in rules.external_kinds:
            continue
        outcome, reason = provider_check(request, node, size_class, rules, status[node.id])
        if outcome == "allow":
            return node.id, reason, rejected
        rejected.append((node.id, reason))
    return None, "", rejected


def provider_check(
    request: Request, node: Node, size_class: str, rules: Rules, status: NodeStatus
) -> tuple[str, str]:
    """The first refusal, or the external check's allow reason."""
    allowed = external.check(request, node, rules)
    for outcome, reason in (
        allowed,
        urgency.tier_check(request, node, rules),
        models.check(request, node, rules, size_class),
    ):
        if outcome != "allow":
            return outcome, reason
    return allowed
