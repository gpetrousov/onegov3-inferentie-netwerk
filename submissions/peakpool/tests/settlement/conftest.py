"""Helper to write decision-log records for settlement tests. All values simulated."""

from peakpool.contract import LogRecord

PARTICIPANT = {
    "ministerie": "staat",
    "uitvoering": "staat",
    "provincie": "provincie",
    "gemeenten": "gemeenten",
}
NODE_OWNER = {
    "min-rc1": "ministerie",
    "uvo-rc1": "uitvoering",
    "prov-dc1": "provincie",
    "gem-shared": "gemeenten",
}


def rec(rid, org, decision, node=None, size=None, tin=0, tout=0, dc="intern"):
    """One LogRecord; participants follow from the organisation and the node owner."""
    return LogRecord(
        rid,
        "2026-12-09T10:00:00Z",
        org,
        PARTICIPANT[org],
        dc,
        "batch",
        "samenvatten",
        decision,
        "test",
        executing_node=node,
        executing_participant=PARTICIPANT.get(NODE_OWNER.get(node)),
        size_class=size,
        tokens_in=tin,
        tokens_out=tout,
    )
