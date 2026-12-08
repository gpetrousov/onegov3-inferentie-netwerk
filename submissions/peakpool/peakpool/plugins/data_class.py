"""Where a data class may run (rules/data_classes.yaml). Pure function, never calls a model. Simulated."""

from peakpool.contract import Node, Request
from peakpool.plugins import external
from peakpool.plugins.rules import Rules


def relation(request: Request, node: Node, rules: Rules) -> str:
    """own_node, other_organisation or external. 'Own' is the requesting role, not its legal person."""
    if rules.node_rules[node.id].kind in rules.external_kinds:
        return "external"
    if node.owner == request.requesting_org:
        return "own_node"
    return "other_organisation"


def check(request: Request, node: Node, rules: Rules) -> tuple[str, str]:
    dc = request.data_class
    if dc is None:
        return "deny", "no data class (fail closed)"
    if dc not in rules.data_classes:
        return "deny", f"unknown data class {dc!r} (fail closed)"

    row = rules.data_classes[dc]
    nr = rules.node_rules[node.id]
    rel = relation(request, node, rules)

    if rel == "own_node":
        return "allow", f"{dc} on own node"

    if not row.other_organisation and not row.external:
        # Lawyer question 8: a leased node under the owner's control, only if the switch is on.
        if rules.params["switches"]["leased_nodes_allowed"] and nr.leased_to == request.requesting_org:
            return "allow", f"{dc} on a node leased to {request.requesting_org} (lawyer question 8)"
        return "deny", f"{dc} never leaves its owner"

    if rel == "external":
        if not row.external:
            return "deny", f"{dc} never goes to an external provider"
        return external.check(request, node, rules)

    if not row.other_organisation:
        return "deny", f"{dc} stays with its owner"
    if dc not in nr.accepts_data_classes:
        return "deny", f"data class {dc} not accepted"
    if row.processing_agreement and request.requesting_org not in nr.processing_agreements:
        pair = f"{node.owner} and {request.requesting_org}"
        return "deny", f"{dc} needs a processing agreement: none between {pair}"
    if row.dedicated_slice and not nr.dedicated_slice:
        return "deny", f"{dc} needs a dedicated MIG slice or GPU: none at {node.id}"
    return "allow", f"{dc} allowed at another organisation's node"
