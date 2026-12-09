"""Routing step 1, intake: set the requesting org, refuse without a valid data class, pick the model size."""

from inferentienet.model import load_world

from peakpool.contract import Decision, Request

DATA_CLASSES = ["openbaar", "intern", "vertrouwelijk", "bijzonder"]

# The task -> model size table, reused from the starter's data/policy.yaml.
TASK_MODELS = load_world().policy.task_models


def size_class_for(task_type: str, tokens_in: int) -> str | None:
    """The first rule in the task table that matches the task and, if the rule has one, its token limit."""
    for rule in TASK_MODELS:
        if rule.task != task_type:
            continue
        if rule.max_tokens_in_per_request and tokens_in > rule.max_tokens_in_per_request:
            continue
        return rule.model_class
    return None


def intake(request: Request, gateway_org: str) -> tuple[Request, str, str] | Decision:
    """Return (request, size_class, reason) to pass the request on, or a refused Decision.

    gateway_org is the organisation whose gateway received the request. It replaces whatever the client sent.
    """
    request.requesting_org = gateway_org

    if request.data_class not in DATA_CLASSES:
        return Decision("refused", f"data class {request.data_class!r} is missing or unknown (fail closed)")

    size_class = size_class_for(request.task_type, request.tokens_in // request.requests)
    if size_class is None:
        return Decision("refused", f"no model size for task {request.task_type!r} (fail closed)")

    reason = f"task {request.task_type!r} with {request.tokens_in} input tokens needs a {size_class} model"
    return request, size_class, reason
