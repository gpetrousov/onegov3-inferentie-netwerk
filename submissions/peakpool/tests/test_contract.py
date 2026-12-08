from peakpool.contract import Decision, LogRecord, Request


def test_world_loads(world):
    assert set(world["nodes"]) == {"min-rc1", "uvo-rc1", "prov-dc1", "gem-shared", "eu-cloud"}
    request = Request("r1", "uitvoering", "intern", "batch", "analyse", 20_000, 2_000)
    decision = Decision("federated", "home full", node="prov-dc1")
    assert decision.node in world["nodes"]
    assert request.requesting_org in world["participants"]["staat"].sub_accounts
    LogRecord(
        request.id,
        "2026-12-10T10:00:00Z",
        request.requesting_org,
        "staat",
        request.data_class,
        request.urgency,
        request.task_type,
        decision.outcome,
        decision.reason,
    )
