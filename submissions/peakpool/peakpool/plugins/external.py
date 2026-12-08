"""When an external provider may take work (rules/external_providers.yaml). Pure function. Simulated.

The router tries an external provider only when no network node is eligible; this check says whether one may.
"""

from peakpool.contract import Node, Request
from peakpool.plugins.rules import Rules


def check(request: Request, node: Node, rules: Rules) -> tuple[str, str]:
    nr = rules.node_rules[node.id]
    if nr.kind not in rules.external_kinds:
        return "deny", f"{node.id} is not an external provider"
    row = rules.data_classes.get(request.data_class)
    if row is None:
        return "deny", "no data class (fail closed)"
    if not row.external:
        return "deny", f"{request.data_class} never goes to an external provider"
    if request.data_class not in nr.accepts_data_classes:
        return "deny", f"data class {request.data_class} not accepted"

    for cid, cond in rules.external_conditions.items():
        prop = cond.get("starter_property")
        if prop is not None:
            met = prop in nr.properties
        elif cond.get("only_with_personal_data") and not row.personal_data:
            continue
        else:
            met = nr.external_flags.get(cid, False)
        if not met:
            return "deny", f"external condition not met: {cid}"

    if request.requesting_org not in nr.procurement_contracts:
        return "deny", f"no own procurement contract of {request.requesting_org} with {node.id}"
    org = request.requesting_org
    return "allow", f"external provider {node.id}: all conditions met, own contract of {org}"
