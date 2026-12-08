"""Whether a node hosts a model of the size class. Pure function, simulated data only.

The size class comes from the router's intake step (peakpool/router/intake.py); the model per size class
is in rules/models.yaml.
"""

from peakpool.contract import Node, Request
from peakpool.plugins.rules import Rules


def check(request: Request, node: Node, rules: Rules, size_class: str) -> tuple[str, str]:
    """allow if the node hosts a model of the size class, else deny."""
    for model_id in node.models:
        if rules.model_class.get(model_id) == size_class:
            return "allow", f"hosts {model_id} ({size_class})"
    return "deny", f"model class {size_class} not hosted"
