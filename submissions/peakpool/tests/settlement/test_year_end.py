"""Sub-issue: year-end rule (plafond)."""

import copy

import pytest

from peakpool.settlement.year_end import year_end


def test_year_end_under_the_cap(rules):
    new, payments = year_end({"a": -2, "b": 2}, {"a": 100, "b": 100}, rules, {"a": 2.0, "b": 3.0})
    assert payments == [] and new == {"a": -2, "b": 2}  # cap 5% x 100 = 5 hours


def test_year_end_over_the_cap_with_two_creditors(rules):
    balances = {"a": -20.0, "b": 15.0, "c": 5.0}
    new, payments = year_end(balances, {"a": 100, "b": 60, "c": 40}, rules, {"b": 3.0, "c": 2.0})
    # cap 5 hours, excess 15 split 3:1 over b and c
    assert [(p["creditor"], p["hours"], p["eur"]) for p in payments] == [
        ("b", 11.25, 33.75),
        ("c", 3.75, 7.5),
    ]
    assert new == pytest.approx({"a": -5.0, "b": 3.75, "c": 1.25})
    assert sum(new.values()) == pytest.approx(0)


def test_year_end_plafond_zero_is_full_zeroing(rules):
    zero = copy.deepcopy(rules)
    zero.params["plafond"]["share_of_annual_turnover"] = 0.0
    new, _ = year_end({"a": -20.0, "b": 15.0, "c": 5.0}, {"a": 100}, zero, {"b": 3.0, "c": 2.0})
    assert new == pytest.approx({"a": 0.0, "b": 0.0, "c": 0.0})


def test_leaving_participant_settles_everything(rules):
    new, _ = year_end({"a": -2.0, "b": 2.0}, {"a": 100}, rules, {"b": 3.0}, leaving=("a",))
    assert new == pytest.approx({"a": 0.0, "b": 0.0})
