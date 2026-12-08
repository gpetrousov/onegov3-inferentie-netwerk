"""Sub-issue: data-class placement table and check. One test per row, plus missing and unknown class."""

import pytest

from peakpool.plugins import data_class

from .conftest import req

ALL_SITES = ["min-rc1", "prov-dc1", "gem-shared", "onderzoek-ai", "eu-cloud"]


def test_missing_data_class_is_refused(rules):
    assert data_class.check(req(data_class=None), rules.nodes["uvo-rc1"], rules) == (
        "deny",
        "no data class (fail closed)",
    )


def test_unknown_data_class_is_refused(rules):
    outcome, reason = data_class.check(req(data_class="geheim"), rules.nodes["uvo-rc1"], rules)
    assert outcome == "deny" and "fail closed" in reason


@pytest.mark.parametrize("dc", ["openbaar", "intern"])
def test_row_openbaar_and_intern_run_own_other_and_external(rules, dc):
    r = req(org="uitvoering", data_class=dc)
    assert data_class.check(r, rules.nodes["uvo-rc1"], rules)[0] == "allow"
    assert data_class.check(r, rules.nodes["prov-dc1"], rules)[0] == "allow"
    assert data_class.check(r, rules.nodes["eu-cloud"], rules)[0] == "allow"
    assert rules.data_classes[dc].dedicated_slice is False  # shared batching allowed


def test_row_vertrouwelijk_needs_agreement_and_dedicated_slice_never_external(rules):
    """Demo step 8: provincie's vertrouwelijk request."""
    r = req(org="provincie", data_class="vertrouwelijk", urgency="interactief")
    assert data_class.check(r, rules.nodes["prov-dc1"], rules)[0] == "allow"
    assert data_class.check(r, rules.nodes["uvo-rc1"], rules)[0] == "allow"
    outcome, reason = data_class.check(r, rules.nodes["min-rc1"], rules)
    assert outcome == "deny" and "vertrouwelijk needs a dedicated MIG slice or GPU" in reason
    assert data_class.check(r, rules.nodes["gem-shared"], rules) == (
        "deny",
        "data class vertrouwelijk not accepted",
    )
    assert data_class.check(r, rules.nodes["eu-cloud"], rules) == (
        "deny",
        "vertrouwelijk never goes to an external provider",
    )


def test_vertrouwelijk_without_processing_agreement_is_refused(rules):
    r = req(org="gemeenten", data_class="vertrouwelijk")
    outcome, reason = data_class.check(r, rules.nodes["uvo-rc1"], rules)
    assert outcome == "deny" and "needs a processing agreement" in reason


def test_vertrouwelijk_inside_one_legal_person_needs_and_has_an_agreement(rules):
    """One legal person (staat), but two controllers: the agreement is listed in nodes.yaml."""
    assert "ministerie" in rules.node_rules["uvo-rc1"].processing_agreements
    r = req(org="ministerie", data_class="vertrouwelijk")
    assert data_class.check(r, rules.nodes["uvo-rc1"], rules)[0] == "allow"


@pytest.mark.parametrize("site", ALL_SITES)
def test_row_bijzonder_never_leaves_its_owner(rules, site):
    """Demo step 2: also min-rc1, although it belongs to the same legal person (staat)."""
    r = req(org="uitvoering", data_class="bijzonder", task="analyse")
    assert data_class.check(r, rules.nodes[site], rules) == ("deny", "bijzonder never leaves its owner")


def test_bijzonder_runs_on_its_own_node(rules):
    r = req(org="uitvoering", data_class="bijzonder", task="analyse")
    assert data_class.check(r, rules.nodes["uvo-rc1"], rules)[0] == "allow"
