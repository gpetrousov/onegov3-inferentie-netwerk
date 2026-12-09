"""Helper to write decision-log records for settlement tests. All values simulated.

Participants and node owners come from rules/, so the tests follow the register and the node list.
"""

from peakpool.contract import LogRecord
from peakpool.plugins.participants import participant_of
from peakpool.plugins.rules import load_rules

RULES = load_rules()


def rec(rid, org, decision, node=None, size=None, tin=0, tout=0, dc="intern"):
    """One LogRecord; participants follow from the organisation and the node owner."""
    owner = RULES.nodes[node].owner if node else None
    return LogRecord(
        rid,
        "2026-12-09T10:00:00Z",
        org,
        participant_of(org, RULES),
        dc,
        "batch",
        "samenvatten",
        decision,
        "test",
        executing_node=node,
        executing_participant=participant_of(owner, RULES) if owner else None,
        size_class=size,
        tokens_in=tin,
        tokens_out=tout,
    )


# The demo log of docs/demo-script.md, steps 0 to 11. Decisions follow peakpool/contract.py.
TARIFFS = {"staat": 2.50, "provincie": 3.00, "gemeenten": 2.80}  # test values; demo step 11 uses 3.00

CORE = [  # steps 0 to 4
    rec("L1", "gemeenten", "local", "gem-shared", "klein", 200_000, 50_000, "openbaar"),
    rec("F1", "ministerie", "refused", dc=None),
    rec("I1", "uitvoering", "federated", "prov-dc1", "middel", 20_000_000, 2_000_000),
    rec("B1", "uitvoering", "local", "uvo-rc1", "groot", 5_000_000, 500_000, "bijzonder"),
    rec("B2", "uitvoering", "local", "uvo-rc1", "groot", 2_000_000, 200_000, "bijzonder"),
]
OPTIONAL = [  # steps 7a to 11
    rec("K1", "uitvoering", "local", "uvo-rc1", "middel", 500_000, 100_000),
    rec("K2", "provincie", "federated", "uvo-rc1", "groot", 500_000, 100_000),
    rec("V1", "provincie", "federated", "uvo-rc1", "middel", 1_000_000, 200_000, "vertrouwelijk"),
    rec("C1", "provincie", "federated", "uvo-rc1", "groot", 20_000_000, 2_000_000, "openbaar"),
    rec("S1", "uitvoering", "federated", "min-rc1", "middel", 4_000_000, 400_000),
    rec("G1", "gemeenten", "federated", "prov-dc1", "klein", 10_000_000, 1_000_000, "openbaar"),
]


def by_id(rid):
    return next(r for r in CORE + OPTIONAL if r.request_id == rid)
