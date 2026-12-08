"""Task type to model size, and whether a node hosts that size. Pure functions, simulated data only.

The task table is the starter's `task_models` (data/policy.yaml), read unchanged; the model per size class
is in rules/models.yaml.
"""

from peakpool.contract import Node, Request
from peakpool.plugins.rules import Rules


def model_for(request: Request, rules: Rules) -> tuple[str | None, str | None, str]:
    """(size_class, model_id, reason). size_class is None if no rule matches: refused (fail closed)."""
    for rule in rules.task_models:
        if rule.task != request.task_type:
            continue
        if rule.max_tokens_in_per_request and request.tokens_in > rule.max_tokens_in_per_request:
            continue
        size = rule.model_class
        return size, rules.size_models[size], f"task table: {request.task_type} → {size}"
    return None, None, f"no model size for task {request.task_type!r} (fail closed)"


def check(request: Request, node: Node, rules: Rules, size_class: str) -> tuple[str, str]:
    """allow if the node hosts a model of the size class, else deny."""
    for model_id in node.models:
        if rules.model_class.get(model_id) == size_class:
            return "allow", f"hosts {model_id} ({size_class})"
    return "deny", f"model class {size_class} not hosted"
