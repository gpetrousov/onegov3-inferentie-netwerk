"""Sub-issue: parameters, lawyer switches and config validation. Changing a value changes an outcome (S1)."""

import shutil
from pathlib import Path

import pytest
import yaml

from peakpool.plugins import data_class, urgency
from peakpool.plugins.rules import RULES_DIR, RulesError, load_rules

from .conftest import req


def copy_rules(tmp_path: Path) -> Path:
    target = tmp_path / "rules"
    shutil.copytree(RULES_DIR, target)
    return target


def edit(path: Path, change) -> None:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    change(raw)
    path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")


def test_rule_files_load_with_documented_defaults(rules):
    p = rules.params
    assert p.ondergrens_share == 0.10
    assert p.plafond_share == 0.05
    assert p.min_gain_s == {"interactief": 2, "batch": 600}
    assert p.kritiek_missing_model_max_host_share == 0.10
    assert p.pause_move_offer_after_min == 30
    assert p.pause_review_per_month == 5
    assert p.utilisation_norm == 0.60
    assert p.emergency_max_hours == 72


def test_lawyer_switches_have_the_defaults_we_build(rules):
    p = rules.params
    assert p.settlement_mode == "credits"  # Q1
    assert p.settlement_frequency == "yearly"  # Q6
    assert p.use_actual_utilisation is False  # Q7
    assert p.leased_nodes_allowed is False  # Q8
    assert p.high_risk_log_filter_enabled is False  # Q10
    assert p.emergency_mode_enabled is False  # Q13
    assert all(nr.leased_to is None for nr in rules.node_rules.values())


def test_every_switch_has_a_comment_naming_its_lawyer_question():
    text = (RULES_DIR / "parameters.yaml").read_text(encoding="utf-8")
    for q in ("Q1", "Q6", "Q7", "Q8", "Q10", "Q13", "question 9"):
        assert q in text


def test_every_rule_file_is_labelled_simulated():
    for path in RULES_DIR.glob("*.yaml"):
        assert yaml.safe_load(path.read_text(encoding="utf-8"))["simulated"] is True, path.name


def test_changing_min_gain_changes_the_routing_outcome(tmp_path):
    """Demo step 3: a gain of 58 min 59 s moves the batch job. With min_gain batch at 1 hour it stays home."""
    gain_step3 = 58 * 60 + 59
    assert urgency.gain_is_enough("batch", gain_step3, load_rules())[0] is True

    d = copy_rules(tmp_path)
    edit(d / "parameters.yaml", lambda raw: raw["min_gain_s"].update(batch=3600))
    assert urgency.gain_is_enough("batch", gain_step3, load_rules(d))[0] is False


def test_changing_the_data_class_table_changes_the_outcome(tmp_path, rules):
    request = req(org="provincie", data_class="intern")
    assert data_class.check(request, rules.nodes["eu-cloud"], rules)[0] == "allow"

    d = copy_rules(tmp_path)
    edit(d / "data_classes.yaml", lambda raw: raw["classes"]["intern"].update(external=False))
    changed = load_rules(d)
    assert data_class.check(request, changed.nodes["eu-cloud"], changed) == (
        "deny",
        "intern never goes to an external provider",
    )


@pytest.mark.parametrize(
    "file, change, message",
    [
        ("parameters.yaml", lambda r: r["min_gain_s"].pop("batch"), "missing key 'batch'"),
        (
            "parameters.yaml",
            lambda r: r["plafond"].update(share_of_annual_turnover="5%"),
            "expected a number",
        ),
        ("parameters.yaml", lambda r: r["ondergrens"].update(share_of_capacity_opened=1.5), "outside"),
        ("parameters.yaml", lambda r: r["switches"].update(settlement_mode="barter"), "not one of"),
        ("parameters.yaml", lambda r: r["switches"].update(emergency_mode_enabled="no"), "true or false"),
        ("parameters.yaml", lambda r: r["log"]["fields"].append("prompt"), "unknown log fields"),
        (
            "data_classes.yaml",
            lambda r: r["classes"]["bijzonder"].update(other_organisation=True),
            "never leaves",
        ),
        ("data_classes.yaml", lambda r: r["classes"].pop("intern"), "expected exactly"),
        ("urgency.yaml", lambda r: r["classes"]["batch"].update(rank=1), "same rank"),
        (
            "models.yaml",
            lambda r: r["size_classes"]["groot"].update(model="nl-klein-8b"),
            "is not a groot model",
        ),
        (
            "participants.yaml",
            lambda r: r["participants"]["staat"]["track"].update({2026: "barter"}),
            "not one of",
        ),
        ("participants.yaml", lambda r: r["participants"].pop("provincie"), "without a participant"),
        ("nodes.yaml", lambda r: r["nodes"].pop("uvo-rc1"), "'uvo-rc1' is missing"),
        (
            "nodes.yaml",
            lambda r: r["nodes"]["prov-dc1"].update(leased_to="provincie"),
            "leased_nodes_allowed",
        ),
        (
            "nodes.yaml",
            lambda r: r["nodes"]["prov-dc1"].update(processing_agreements=["Gemeente X"]),
            "not a starter",
        ),
        ("external_providers.yaml", lambda r: r["providers"].pop("eu-cloud"), "missing key 'eu-cloud'"),
        ("urgency.yaml", lambda r: r.update(simulated=False), "simulated: true"),
    ],
)
def test_a_bad_or_missing_value_fails_loudly(tmp_path, file, change, message):
    d = copy_rules(tmp_path)
    edit(d / file, change)
    with pytest.raises(RulesError, match=message):
        load_rules(d)


def test_a_missing_rule_file_fails_loudly(tmp_path):
    d = copy_rules(tmp_path)
    (d / "nodes.yaml").unlink()
    with pytest.raises(RulesError, match="nodes.yaml is missing"):
        load_rules(d)


def test_start_mode_participant_cannot_be_on_the_credit_track(tmp_path):
    d = copy_rules(tmp_path)

    def gemeenten_without_nodes(raw):
        raw["participants"]["gemeenten"]["track"] = {2026: "credit"}

    edit(d / "participants.yaml", gemeenten_without_nodes)
    load_rules(d)  # gemeenten owns gem-shared, so credit is allowed

    # Remove the node owner by moving gemeenten into a participant of its own without nodes is not possible
    # in the starter network, so check the rule on a participant that owns no site.
    def add_participant_without_nodes(raw):
        raw["participants"]["provincie"]["sub_accounts"] = []
        raw["participants"]["provincie2"] = {
            "name": "Provincie (fictief)",
            "sub_accounts": ["provincie"],
            "track": {2026: "credit"},
            "tariff_inputs": None,
        }
        raw["participants"]["leeg"] = {
            "name": "Zonder nodes (fictief)",
            "sub_accounts": [],
            "track": {2026: "credit"},
            "tariff_inputs": None,
        }

    edit(d / "participants.yaml", add_participant_without_nodes)
    with pytest.raises(RulesError, match="start mode"):
        load_rules(d)
