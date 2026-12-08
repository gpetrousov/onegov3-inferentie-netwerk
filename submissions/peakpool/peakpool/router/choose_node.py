"""Routing step: pick the eligible node that finishes first, or stay home if the gain is too small.

Run time comes from the starter's model and site data: reference GPU-seconds for the tokens, divided by
the site's speed. Price is never a criterion; a max price only filters nodes out. Simulated data only.
"""

from inferentienet.model import load_world

from peakpool.contract import Decision, Request
from peakpool.plugins import urgency
from peakpool.plugins.rules import Rules

NETWORK = load_world().network


def run_s(request: Request, size_class: str, node_id: str, rules: Rules) -> float:
    """Seconds one GPU of this node needs for the request."""
    model = NETWORK.models[rules.size_models[size_class]]
    return model.ref_gpu_seconds(request.tokens_in, request.tokens_out) / NETWORK.sites[node_id].speed_factor


def price_eur(request: Request, size_class: str, node_id: str, rules: Rules) -> float:
    return run_s(request, size_class, node_id, rules) / 3600 * rules.nodes[node_id].tariff_eur_per_gpu_hour


def choose_node(
    request: Request, size_class: str, eligible: list[str], home_wait_s: float, rules: Rules
) -> Decision | None:
    """Return a federated Decision, a wait Decision (stay home), or None when no eligible node is left.

    home_wait_s is how long the request would wait for a GPU at home; it runs right away on an eligible node.
    """
    if request.max_price_eur is not None:
        eligible = [n for n in eligible if price_eur(request, size_class, n, rules) <= request.max_price_eur]
    if not eligible:
        return None

    overhead = NETWORK.transfer_overhead_s["federatie"]
    completion = {n: run_s(request, size_class, n, rules) + overhead for n in eligible}
    # Earliest completion first; fewer pauses this month breaks a tie.
    best = min(eligible, key=lambda n: (completion[n], rules.node_rules[n].pauses_this_month))

    # At home: wait for a GPU, then run on the fastest home node with the model. No such node: never at home.
    home_runs = [
        run_s(request, size_class, n.id, rules)
        for n in rules.nodes.values()
        if n.owner == request.requesting_org and hosts(n.id, size_class, rules)
    ]
    home_completion = home_wait_s + min(home_runs) if home_runs else float("inf")

    gain = home_completion - completion[best]
    enough, reason = urgency.gain_is_enough(request.urgency, gain, rules)
    if not enough:
        return Decision("wait", reason)
    return Decision("federated", f"{best} finishes earliest ({completion[best]:.0f} s); {reason}", node=best)


def hosts(node_id: str, size_class: str, rules: Rules) -> bool:
    return any(rules.model_class.get(m) == size_class for m in rules.nodes[node_id].models)
