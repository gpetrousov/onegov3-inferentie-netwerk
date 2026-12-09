"""Sub-issue: settlement mode per request, one test per branch. Records from the demo script."""

import pytest

from peakpool.settlement.ledger import Ledger
from peakpool.settlement.mode import settlement_mode

from .conftest import rec

RECORDS = {
    "F1": rec("F1", "ministerie", "refused", dc=None),
    "L1": rec("L1", "gemeenten", "local", "gem-shared", "klein", 200_000, 50_000, "openbaar"),
    "B1": rec("B1", "uitvoering", "local", "uvo-rc1", "groot", 5_000_000, 500_000, "bijzonder"),
    "I1": rec("I1", "uitvoering", "federated", "prov-dc1", "middel", 20_000_000, 2_000_000),
    "S1": rec("S1", "uitvoering", "federated", "min-rc1", "middel", 4_000_000, 400_000),
    "G1": rec("G1", "gemeenten", "federated", "prov-dc1", "klein", 10_000_000, 1_000_000, "openbaar"),
}


@pytest.mark.parametrize(
    "rid, mode",
    [("F1", "none"), ("L1", "own"), ("B1", "own"), ("I1", "credits"), ("S1", "internal"), ("G1", "money")],
)
def test_one_mode_per_branch(rules, rid, mode):
    assert settlement_mode(RECORDS[rid], rules, Ledger(rules), 1.0)[0] == mode


def test_crossing_the_ondergrens_bills_the_whole_request_in_money(rules):
    ledger = Ledger(rules, limits={"staat": 0.5, "provincie": 0.5, "gemeenten": 0})
    mode, reason = settlement_mode(RECORDS["I1"], rules, ledger, 1.0)
    assert mode == "money" and "ondergrens" in reason


def test_external_provider(rules):
    r = rec("E1", "provincie", "external", "eu-cloud", "klein", 1_000, 100, "openbaar")
    assert settlement_mode(r, rules, Ledger(rules), 0.1)[0] == "external"
