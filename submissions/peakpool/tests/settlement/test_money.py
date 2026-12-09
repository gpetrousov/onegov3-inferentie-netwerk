"""Sub-issue: money lines and the monthly euro statement."""

import pytest

from peakpool.settlement.money import money_line, monthly_statement, print_statement

TARIFFS = {"staat": 2.50, "provincie": 3.00}  # test values


def test_money_line_uses_the_executors_tariff():
    # demo step 11: gemeenten (money track) uses 0.16 credits on prov-dc1
    line = money_line("G1", "gemeenten", "provincie", 0.16, TARIFFS)
    assert (line.payer, line.payee, line.tariff_eur) == ("gemeenten", "provincie", 3.00)
    assert line.eur == pytest.approx(0.48)


def test_missing_tariff_fails_loudly():
    with pytest.raises(ValueError, match="no cost tariff"):
        money_line("X", "gemeenten", "provincie", 1.0, {"provincie": None})
    with pytest.raises(ValueError, match="no cost tariff"):
        monthly_statement([("gemeenten", "provincie", 1.0)], {"provincie": None})


def test_statement_values_every_deal_at_the_executors_tariff():
    deals = [("staat", "provincie", 1.0), ("provincie", "staat", 2.0)]
    s = monthly_statement(deals, TARIFFS)
    assert s["staat"] == pytest.approx(
        {"received_hours": 1.0, "cost_eur": 3.0, "given_hours": 2.0, "income_eur": 5.0}
    )
    assert s["provincie"] == pytest.approx(
        {"received_hours": 2.0, "cost_eur": 5.0, "given_hours": 1.0, "income_eur": 3.0}
    )
    assert print_statement(s, "2026-12").startswith("SIMULATED")
