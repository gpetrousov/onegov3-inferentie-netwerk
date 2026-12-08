"""Rule checks as pure functions, one module per rule (owner: Tatiana).

Every check has the same shape and never calls a model:
    check(request, node, params) -> CheckResult(outcome, reason), outcome in {"allow", "deny", "wait"}
The types live in peakpool/contract.py.
"""
