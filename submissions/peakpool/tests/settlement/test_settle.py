"""Sub-issue: settle(log). Expected values from docs/demo-script.md (step 5 and the final check)."""

import dataclasses
import json

import pytest

from peakpool.log import read_log
from peakpool.settlement.money import print_statement
from peakpool.settlement.settle import settle

from .conftest import CORE, OPTIONAL, TARIFFS


def test_step_5_core_balances(rules):
    result = settle(CORE, rules, TARIFFS)
    assert result.balances == pytest.approx({"staat": -1.00, "provincie": 1.00, "gemeenten": 0.0}, abs=1e-9)
    assert sum(result.balances.values()) == pytest.approx(0, abs=1e-9)
    assert result.money_lines == [] and result.internal_lines == []


def test_final_settlement_check_whole_run(rules):
    result = settle(CORE + OPTIONAL, rules, TARIFFS)
    assert result.balances == pytest.approx({"staat": 2.066, "provincie": -2.066, "gemeenten": 0.0}, abs=1e-9)
    assert sum(result.balances.values()) == pytest.approx(0, abs=1e-9)
    assert len(result.internal_lines) == 1 and result.internal_lines[0]["credits"] == pytest.approx(0.20)
    assert result.internal_lines[0]["from_sub_account"] == "uitvoering"
    assert result.internal_lines[0]["to_sub_account"] == "ministerie"
    [line] = result.money_lines
    assert (line.payer, line.payee) == ("gemeenten", "provincie")
    assert line.eur == pytest.approx(0.48, abs=1e-9)


def test_monthly_statement(rules):
    result = settle(CORE + OPTIONAL, rules, TARIFFS)
    s = result.statement
    assert s["provincie"]["given_hours"] == pytest.approx(1.00 + 0.16)  # I1 and G1
    assert s["gemeenten"]["cost_eur"] == pytest.approx(0.48)
    assert "staat" in s and s["staat"]["income_eur"] == pytest.approx((0.086 + 0.06 + 2.92) * 2.50)
    assert print_statement(s, "2026-12").startswith("SIMULATED")


def test_settle_reads_a_json_lines_log(tmp_path, rules):
    path = tmp_path / "log.jsonl"
    path.write_text("\n".join(json.dumps(dataclasses.asdict(r)) for r in CORE + OPTIONAL))
    result = settle(read_log(path), rules, TARIFFS)
    assert result.balances["staat"] == pytest.approx(2.066)


def test_missing_tariff_fails_loudly(rules):
    with pytest.raises(ValueError, match="no cost tariff"):
        settle(CORE + OPTIONAL, rules, {"staat": None, "provincie": None, "gemeenten": None})


def test_paused_request_pays_only_the_executed_share(rules):
    """Pause rule: the guest pays only for executed work (LogRecord.executed_share)."""
    full = [r for r in OPTIONAL if r.request_id == "K2"]
    half = [dataclasses.replace(full[0], executed_share=0.5)]
    paid_full = settle(full, rules, TARIFFS).balances["provincie"]
    paid_half = settle(half, rules, TARIFFS).balances["provincie"]
    assert paid_full != 0
    assert paid_half == pytest.approx(paid_full / 2)


def test_turnover_counts_hours_given_and_received_in_credits_and_money(rules):
    result = settle(CORE + OPTIONAL, rules, TARIFFS)
    g1 = result.money_lines[0].credits  # gemeenten -> provincie, paid in money
    assert result.turnover["gemeenten"] == pytest.approx(g1)
    assert result.turnover["provincie"] == pytest.approx(
        result.statement["provincie"]["given_hours"] + result.statement["provincie"]["received_hours"]
    )
