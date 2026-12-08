"""All node checks in one fixed order, for the router. Pure function, simulated data only.

Order (docs/demo-script.md): data class, urgency tier, security level, model class, admission and
reserve window.
The first check that does not allow gives the reason that goes into rejected_nodes.
"""

from peakpool.contract import Node, Request
from peakpool.plugins import capacity, data_class, models, urgency
from peakpool.plugins.capacity import NodeStatus
from peakpool.plugins.rules import Rules


def check(request: Request, node: Node, rules: Rules, size_class: str, status: NodeStatus) -> tuple[str, str]:
    steps = (
        lambda: data_class.check(request, node, rules),
        lambda: urgency.tier_check(request, node, rules),
        lambda: capacity.security_check(request, node, rules),
        lambda: models.check(request, node, rules, size_class),
        lambda: capacity.check(request, node, rules, status),
    )
    reasons = []
    for step in steps:
        outcome, reason = step()
        if outcome != "allow":
            return outcome, reason
        reasons.append(reason)
    return "allow", "; ".join(reasons)
