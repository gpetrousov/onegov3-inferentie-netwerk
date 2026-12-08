"""Sub-issue: external provider conditions and check. One test per missing condition."""

import copy
import dataclasses

import pytest

from peakpool.plugins import external

from .conftest import req


def with_provider(rules, site, **changes):
    changed = copy.deepcopy(rules)
    changed.node_rules[site] = dataclasses.replace(changed.node_rules[site], **changes)
    return changed


def test_eu_cloud_takes_intern_under_own_contract(rules):
    assert (
        external.check(req(org="provincie", data_class="intern"), rules.nodes["eu-cloud"], rules)[0]
        == "allow"
    )


def test_research_site_counts_as_external_and_gets_nothing(rules):
    """It has no zero data retention in the starter data."""
    outcome, reason = external.check(req(data_class="openbaar"), rules.nodes["onderzoek-ai"], rules)
    assert outcome == "deny" and reason == "external condition not met: zero_data_retention"


@pytest.mark.parametrize("dc", ["vertrouwelijk", "bijzonder"])
def test_only_openbaar_and_intern_go_external(rules, dc):
    assert external.check(req(data_class=dc), rules.nodes["eu-cloud"], rules)[0] == "deny"


@pytest.mark.parametrize(
    "prop, condition",
    [("eu_jurisdiction", "eu_jurisdiction"), ("zdr", "zero_data_retention"), ("no_training", "no_training")],
)
def test_each_missing_starter_condition_refuses(rules, prop, condition):
    nr = rules.node_rules["eu-cloud"]
    changed = with_provider(rules, "eu-cloud", properties=nr.properties - {prop})
    assert external.check(req(), changed.nodes["eu-cloud"], changed) == (
        "deny",
        f"external condition not met: {condition}",
    )


def test_missing_bio2_supplier_terms_refuses(rules):
    flags = {**rules.node_rules["eu-cloud"].external_flags, "bio2_supplier_terms": False}
    changed = with_provider(rules, "eu-cloud", external_flags=flags)
    assert external.check(req(), changed.nodes["eu-cloud"], changed) == (
        "deny",
        "external condition not met: bio2_supplier_terms",
    )


def test_processing_agreement_matters_only_for_personal_data(rules):
    flags = {**rules.node_rules["eu-cloud"].external_flags, "processing_agreement": False}
    changed = with_provider(rules, "eu-cloud", external_flags=flags)
    assert external.check(req(data_class="intern"), changed.nodes["eu-cloud"], changed)[0] == "allow"

    changed.data_classes["intern"] = dataclasses.replace(changed.data_classes["intern"], personal_data=True)
    assert external.check(req(data_class="intern"), changed.nodes["eu-cloud"], changed) == (
        "deny",
        "external condition not met: processing_agreement",
    )


def test_without_own_procurement_contract_refuses(rules):
    changed = with_provider(rules, "eu-cloud", procurement_contracts=["ministerie"])
    outcome, reason = external.check(req(org="provincie"), changed.nodes["eu-cloud"], changed)
    assert outcome == "deny" and "no own procurement contract" in reason


def test_a_government_node_is_not_an_external_provider(rules):
    assert external.check(req(), rules.nodes["prov-dc1"], rules)[0] == "deny"
