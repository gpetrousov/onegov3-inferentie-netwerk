"""Sub-issue: fallback mode (lawyer question 1): money between separate legal persons, credits inside one."""

import copy

import pytest

from peakpool.settlement.ledger import Ledger
from peakpool.settlement.mode import settlement_mode
from peakpool.settlement.money import net_invoices
from peakpool.settlement.settle import settle

from .conftest import CORE, OPTIONAL, TARIFFS, by_id


def test_fallback_switch_makes_cross_person_deals_money(rules):
    fallback = copy.deepcopy(rules)
    fallback.params["switches"]["settlement_mode"] = "fallback"
    assert settlement_mode(by_id("I1"), fallback, Ledger(fallback), 1.0)[0] == "money"
    assert (
        settlement_mode(by_id("S1"), fallback, Ledger(fallback), 1.0)[0] == "internal"
    )  # credits stay in Staat


def test_fallback_mode_changes_the_settlement(rules):
    fallback = copy.deepcopy(rules)
    fallback.params["switches"]["settlement_mode"] = "fallback"
    result = settle(CORE + OPTIONAL, fallback, TARIFFS)
    assert all(abs(b) < 1e-12 for b in result.balances.values())  # no credits between legal persons
    assert len(result.internal_lines) == 1  # credits stay inside the Staat
    pair = next(n for n in result.netting if n["between"] == ("provincie", "staat"))
    gross_staat_to_prov = 1.00 * 3.00
    gross_prov_to_staat = (0.086 + 0.06 + 2.92) * 2.50
    assert pair["gross_a_to_b"] == pytest.approx(gross_prov_to_staat)
    assert pair["gross_b_to_a"] == pytest.approx(gross_staat_to_prov)
    assert (pair["payer"], pair["payee"]) == ("provincie", "staat")
    assert pair["net_eur"] == pytest.approx(gross_prov_to_staat - gross_staat_to_prov)
    assert net_invoices([]) == []
