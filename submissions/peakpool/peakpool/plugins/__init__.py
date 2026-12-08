"""Rule checks as pure functions, one module per rule (owner: rules owner).

Every check reads the rules from rules/ (see rules/README.md), never calls a model and returns
    (outcome, reason), outcome in {"allow", "deny", "wait"}
Load the rules once with peakpool.plugins.rules.load_rules().
"""
