"""Sub-issue: cost tariff script."""

import copy

import pytest

from peakpool.settlement.capacity import available_hours_per_year
from peakpool.settlement.tariff import compute_tariffs, tariff_from_inputs

SAMPLE = {
    "depreciation": 60_000,
    "electricity_and_cooling": 20_000,
    "datacenter_space": 5_000,
    "staff": 10_000,
    "licences": 2_000,
    "overhead": 2_000,
    "financing": 1_000,
}  # test inputs, EUR per year (fictitious)


def test_available_hours_from_the_starter_network(rules):
    assert available_hours_per_year("provincie", rules) == 4 * 1.0 * 8760
    assert available_hours_per_year("staat", rules) == (6 * 1.0 + 12 * 1.25) * 8760


def test_formula(rules):
    hours = 4 * 8760
    assert tariff_from_inputs(SAMPLE, hours, rules) == pytest.approx(100_000 / (0.60 * hours))


def test_changing_the_norm_changes_the_tariff(rules):
    hours = 4 * 8760
    changed = copy.deepcopy(rules)
    changed.params["tariff"]["utilisation_norm"] = 0.80
    assert tariff_from_inputs(SAMPLE, hours, changed) == pytest.approx(100_000 / (0.80 * hours))
    assert tariff_from_inputs(SAMPLE, hours, changed) < tariff_from_inputs(SAMPLE, hours, rules)


def test_actual_utilisation_switch(rules):
    changed = copy.deepcopy(rules)
    changed.params["switches"]["use_actual_utilisation"] = True
    with pytest.raises(ValueError):
        tariff_from_inputs(SAMPLE, 8760, changed)
    assert tariff_from_inputs({**SAMPLE, "actual_utilisation": 0.5}, 8760, changed) == pytest.approx(
        100_000 / 4380
    )


def test_missing_input_gives_no_tariff(rules):
    with pytest.raises(ValueError, match="missing"):
        tariff_from_inputs({**SAMPLE, "staff": None}, 8760, rules)
    tariffs = compute_tariffs(rules, inputs={"provincie": SAMPLE})
    assert tariffs["provincie"] == pytest.approx(100_000 / (0.60 * 4 * 8760))
    assert tariffs["staat"] is None


def test_incomplete_inputs_stop_the_run_instead_of_a_silent_none(rules):
    with pytest.raises(ValueError, match="missing"):
        compute_tariffs(rules, inputs={"provincie": {**SAMPLE, "staff": None}})


def test_every_participant_in_the_register_has_a_tariff(rules):
    """The simulated inputs in rules/participants.yaml are complete (sources: rules/tariff_inputs.md)."""
    tariffs = compute_tariffs(rules)
    assert set(tariffs) == {"staat", "provincie", "gemeenten"}
    assert all(t is not None and t > 0 for t in tariffs.values())
    assert tariffs["staat"] < tariffs["provincie"] < tariffs["gemeenten"]  # staff does not shrink with size
