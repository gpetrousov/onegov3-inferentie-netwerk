"""Urgency classes: queue order, accepted tiers, minimum gain and the kritiek rule. Pure functions. Simulated.

Queue order depends only on urgency rank and arrival time. Settlement track, credit balance and price
are not inputs, so they cannot change the order.
"""

from peakpool.contract import Node, Request
from peakpool.plugins.rules import Rules


def queue_order(requests: list[Request], rules: Rules) -> list[Request]:
    """Urgency rank first (kritiek, interactief, batch), then arrival time, then request id."""
    return sorted(requests, key=lambda r: (rules.urgency_rank[r.urgency], r.arrival_s, r.id))


def tier_check(request: Request, node: Node, rules: Rules) -> tuple[str, str]:
    """A node accepts guest work only in the tiers it publishes (starter's accepts_from_others)."""
    if node.owner == request.requesting_org:
        return "allow", "own node"
    if request.urgency not in rules.node_rules[node.id].accepts_tiers:
        return "deny", f"tier {request.urgency} not accepted"
    return "allow", f"tier {request.urgency} accepted"


def gain_is_enough(urgency: str, gain_s: float, rules: Rules) -> tuple[bool, str]:
    """Move only if the request finishes at least min_gain earlier elsewhere."""
    if urgency not in rules.params["min_gain_s"]:
        return False, f"{urgency} does not move for a time gain"
    need = rules.params["min_gain_s"][urgency]
    if gain_s >= need:
        return True, f"gain {gain_s:g} s ≥ min_gain {urgency} ({need:g} s)"
    return False, f"gain {gain_s:g} s < min_gain {urgency} ({need:g} s): stays home"


def kritiek_may_leave(request: Request, size_class: str, rules: Rules) -> tuple[bool, str]:
    """Kritiek leaves home only if the requesting organisation has no model of the needed class.

    A capacity shortage is never a reason. A participant without own nodes (start mode) keeps kritiek
    outside the network. Emergency mode is described, not built.
    """
    if request.urgency != "kritiek":
        return True, "not kritiek"
    own = [n for n in rules.nodes.values() if n.owner == request.requesting_org]
    if not own:
        return False, "start mode: kritiek of a participant without own nodes stays outside the network"
    for node in own:
        if any(rules.model_class.get(m) == size_class for m in node.models):
            return False, (
                f"kritiek stays home: own model of class {size_class} exists, "
                "capacity shortage is not an exception"
            )
    names = ", ".join(n.id for n in own)
    return True, f"kritiek missing-model exception: own node {names} has no model of class {size_class}"
