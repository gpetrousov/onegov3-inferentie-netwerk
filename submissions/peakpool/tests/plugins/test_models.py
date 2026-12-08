"""Sub-issue: task type to model size, and model check."""

import pytest

from peakpool.plugins import models

from .conftest import req


@pytest.mark.parametrize(
    "task, tokens_in, size, model",
    [
        ("classificeren", 200_000, "klein", "nl-klein-8b"),
        ("samenvatten", 5_000, "klein", "nl-klein-8b"),
        ("samenvatten", 20_000_000, "middel", "nl-middel-32b"),
        ("analyse", 5_000_000, "groot", "nl-groot-moe"),
        ("zoeken", 1_000, "embedding", "embed-nl"),
    ],
)
def test_model_for_follows_the_task_table(rules, task, tokens_in, size, model):
    assert models.model_for(req(task=task, tin=tokens_in), rules) == (
        size,
        model,
        f"task table: {task} → {size}",
    )


def test_unknown_task_gets_no_model(rules):
    size, model, reason = models.model_for(req(task="dichten"), rules)
    assert size is None and model is None and "fail closed" in reason


def test_model_check(rules):
    r = req()
    assert models.check(r, rules.nodes["gem-shared"], rules, "middel") == (
        "deny",
        "model class middel not hosted",
    )
    assert models.check(r, rules.nodes["min-rc1"], rules, "groot") == ("deny", "model class groot not hosted")
    assert models.check(r, rules.nodes["uvo-rc1"], rules, "groot")[0] == "allow"
