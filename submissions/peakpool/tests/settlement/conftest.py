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
