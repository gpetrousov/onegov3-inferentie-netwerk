"""Sub-issue: credit ledger with the ondergrens (negative balance limit)."""

import pytest

from peakpool.settlement.ledger import Ledger


def test_ondergrens_from_opened_capacity(rules):
    ledger = Ledger(rules)
    assert ledger.limits["provincie"] == pytest.approx(0.10 * 1 * 1.0 * 2190)  # 1 opened GPU on prov-dc1
    assert ledger.limits["staat"] == pytest.approx(0.10 * (2 * 1.0 + 3 * 1.25) * 2190)
    assert ledger.limits["gemeenten"] == 0  # gem-shared opens 0 whole GPUs


def test_zero_sum_and_ondergrens_check(rules):
    ledger = Ledger(rules, limits={"staat": 5, "provincie": 5, "gemeenten": 0})
    ledger.apply("staat", "provincie", 4)
    ledger.apply("provincie", "staat", 1.5)
    assert ledger.total() == pytest.approx(0)
    assert ledger.can_debit("staat", 2.5) is True  # exactly at the ondergrens is allowed
    assert ledger.can_debit("staat", 2.6) is False
    with pytest.raises(ValueError):
        ledger.apply("staat", "provincie", 3)
