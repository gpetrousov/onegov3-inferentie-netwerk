"""Settlement fails closed: a log record it cannot read is an error, never free work. Simulated data only."""

import pytest

from peakpool.settlement.settle import settle

from .conftest import TARIFFS, rec


def test_unknown_decision_is_an_error(rules):
    with pytest.raises(ValueError, match="unknown decision 'run_network'"):
        settle([rec("I1", "uitvoering", "run_network", "prov-dc1", "middel", 20_000_000, 2_000_000)],
               rules, tariffs=TARIFFS)


def test_executed_without_size_class_is_an_error(rules):
    with pytest.raises(ValueError, match="without size_class"):
        settle([rec("I1", "uitvoering", "federated", "prov-dc1", None, 20_000_000, 2_000_000)],
               rules, tariffs=TARIFFS)


def test_executed_without_node_is_an_error(rules):
    with pytest.raises(ValueError, match="without executing_node"):
        settle([rec("I1", "uitvoering", "federated", None, "middel", 1, 1)], rules, tariffs=TARIFFS)


def test_wait_and_refused_settle_nothing(rules):
    result = settle(
        [rec("W1", "uitvoering", "wait"), rec("F1", "ministerie", "refused", dc=None)], rules, tariffs=TARIFFS
    )
    assert {m for m, _ in result.modes.values()} == {"none"}
    assert sum(abs(b) for b in result.balances.values()) == 0


def test_turnover_counts_credit_hours_only(rules):
    result = settle(
        [
            rec("I1", "uitvoering", "federated", "prov-dc1", "middel", 20_000_000, 2_000_000),  # credits 1.00
            rec("G1", "gemeenten", "federated", "prov-dc1", "klein", 10_000_000, 1_000_000),  # money 0.16
        ],
        rules,
        tariffs=TARIFFS,
    )
    assert result.turnover["provincie"] == pytest.approx(1.00, abs=1e-9)
    assert result.turnover["gemeenten"] == 0.0
