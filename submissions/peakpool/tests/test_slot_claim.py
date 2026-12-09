from test_route import DAY, fill, full_network, make_request, no_external

from peakpool.router import route as route_module
from peakpool.router.home_queue import HomeQueue, Job
from peakpool.router.route import new_state, route
from peakpool.router.slot_claim import claim_slot


def test_claim_is_accepted_within_the_opened_capacity(rules):
    queue = HomeQueue()
    accepted, reason = claim_slot(Job(make_request(), 60), "prov-dc1", queue, rules, DAY, 0.0)
    assert accepted and reason.startswith("admission")
    assert len(queue.running) == 1


def test_claim_is_rejected_when_the_node_is_full(rules):
    queue = HomeQueue()
    fill(queue, "provincie", 4, 3600)
    accepted, reason = claim_slot(Job(make_request(), 60), "prov-dc1", queue, rules, DAY, 0.0)
    assert not accepted and reason.startswith("slot claim rejected")
    assert len(queue.running) == 4


def stale_view(monkeypatch, nodes):
    """The gateway still sees these nodes as eligible, but they filled up before the claim."""
    monkeypatch.setattr(route_module, "eligible_nodes", lambda *args: (list(nodes), []))


def test_rejected_claim_falls_back_to_the_next_node(rules, monkeypatch):
    state = new_state(rules, DAY)
    fill(state.queues["uvo-rc1"], "uitvoering", 12, 3600)
    fill(state.queues["min-rc1"], "ministerie", 6, 3600)
    stale_view(monkeypatch, ["min-rc1", "prov-dc1"])
    decision = route(make_request(), "uitvoering", rules, state)
    assert decision.outcome == "federated" and decision.node == "prov-dc1"
    assert decision.rejected[0][0] == "min-rc1" and "slot claim rejected" in decision.rejected[0][1]


def test_rejected_claim_with_no_other_node_waits(rules, monkeypatch):
    rules = no_external(rules)
    state = new_state(rules, DAY)
    full_network(state)
    stale_view(monkeypatch, ["prov-dc1"])
    decision = route(make_request(), "uitvoering", rules, state)
    assert decision.outcome == "wait" and len(state.queues["uvo-rc1"].queued) == 1
    assert decision.rejected[0][0] == "prov-dc1" and "slot claim rejected" in decision.rejected[0][1]
