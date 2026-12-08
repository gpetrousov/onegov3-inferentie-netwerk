"""Sub-issue: model check (the task -> size table is tested in tests/test_intake.py)."""

from peakpool.plugins import models

from .conftest import req


def test_model_check(rules):
    r = req()
    assert models.check(r, rules.nodes["gem-shared"], rules, "middel") == (
        "deny",
        "model class middel not hosted",
    )
    assert models.check(r, rules.nodes["min-rc1"], rules, "groot") == ("deny", "model class groot not hosted")
    assert models.check(r, rules.nodes["uvo-rc1"], rules, "groot")[0] == "allow"
