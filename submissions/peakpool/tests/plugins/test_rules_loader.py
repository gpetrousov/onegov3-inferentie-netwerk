"""Sub-issue: parameters, lawyer switches and config validation. Changing a value changes an outcome (S1)."""

import shutil
from pathlib import Path

import yaml

from peakpool.plugins import data_class, urgency
from peakpool.plugins.rules import RULES_DIR, load_rules

from .conftest import req


def copy_rules(tmp_path: Path) -> Path:
    target = tmp_path / "rules"
    shutil.copytree(RULES_DIR, target)
    return target


def edit(path: Path, change) -> None:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    change(raw)
    path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")


def test_rule_files_load(rules):
    assert rules.params["min_gain_s"] == {"interactief": 2, "batch": 600, "kritiek": 0}
    assert set(rules.participants) == {"staat", "provincie", "gemeenten"}
    assert "eu-cloud" in rules.nodes


def test_lawyer_switches_have_the_defaults_we_build(rules):
    assert rules.params["switches"] == {
        "settlement_mode": "credits",  # Q1
        "settlement_frequency": "yearly",  # Q6
        "use_actual_utilisation": False,  # Q7
        "leased_nodes_allowed": False,  # Q8
        "high_risk_log_filter_enabled": False,  # Q10
        "emergency_mode_enabled": False,  # Q13
    }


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
