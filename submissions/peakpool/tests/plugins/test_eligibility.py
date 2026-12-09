"""All node checks in demo order: the rejected_nodes reasons of docs/demo-script.md."""

from datetime import datetime

from peakpool.plugins import eligibility
from peakpool.plugins.capacity import NodeStatus

from .conftest import WEDNESDAY_10, req


def first_reason(rules, request, site, size, free, **status):
    return eligibility.check(
        request, rules.nodes[site], rules, size, NodeStatus(WEDNESDAY_10, free, **status)
    )


def test_step_3_rejected_nodes(rules):
    r = req(org="uitvoering", data_class="intern", urgency="batch")
    assert first_reason(rules, r, "prov-dc1", "middel", 3)[0] == "allow"
    assert first_reason(rules, r, "min-rc1", "middel", 0) == (
        "deny",
        "no free capacity opened to the network",
    )
    assert first_reason(rules, r, "gem-shared", "middel", 2) == ("deny", "model class middel not hosted")


def test_step_7b_rejected_nodes(rules):
    r = req(org="provincie", data_class="intern", urgency="kritiek", task="analyse")
    assert first_reason(rules, r, "uvo-rc1", "groot", 1)[0] == "allow"
    assert first_reason(rules, r, "min-rc1", "groot", 1) == ("deny", "model class groot not hosted")
    assert first_reason(rules, r, "gem-shared", "groot", 2) == ("deny", "tier kritiek not accepted")


def test_step_8_rejected_nodes(rules):
    r = req(org="provincie", data_class="vertrouwelijk", urgency="interactief")
    assert first_reason(rules, r, "uvo-rc1", "middel", 2)[0] == "allow"
    outcome, reason = first_reason(rules, r, "min-rc1", "middel", 1)
    assert outcome == "deny" and "vertrouwelijk needs a dedicated MIG slice or GPU" in reason
    assert first_reason(rules, r, "gem-shared", "middel", 2) == (
        "deny",
        "data class vertrouwelijk not accepted",
    )


def test_step_11_rejected_nodes(rules):
    r = req(org="gemeenten", data_class="openbaar", urgency="batch", task="classificeren")
    at = datetime(2026, 12, 9, 16, 30)
    assert eligibility.check(r, rules.nodes["prov-dc1"], rules, "klein", NodeStatus(at, 2))[0] == "allow"
    for site in ("min-rc1", "uvo-rc1"):
        assert eligibility.check(r, rules.nodes[site], rules, "klein", NodeStatus(at, 0)) == (
            "deny",
            "no free capacity opened to the network",
        )


def test_bijzonder_is_never_eligible_anywhere_else(rules):
    r = req(org="uitvoering", data_class="bijzonder", task="analyse")
    for site in ("min-rc1", "prov-dc1", "gem-shared", "onderzoek-ai", "eu-cloud"):
        assert first_reason(rules, r, site, "groot", 10) == ("deny", "bijzonder never leaves its owner")
