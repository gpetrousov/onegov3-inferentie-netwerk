from datetime import datetime

from peakpool.contract import Request
from peakpool.plugins.capacity import NodeStatus
from peakpool.router.own_capacity import own_capacity

NOW = datetime(2026, 12, 9, 10, 0)


def make_request(urgency="batch", org="uitvoering"):
    return Request("r1", org, "intern", urgency, "chat", 1_000, 200)


def status(free_gpus):
    """A NodeStatus for every node: the free GPUs given, 0 for the rest."""
    nodes = ["min-rc1", "uvo-rc1", "prov-dc1", "gem-shared", "onderzoek-ai", "eu-cloud"]
    return {node: NodeStatus(NOW, free_gpus.get(node, 0)) for node in nodes}


def test_runs_at_home_when_there_is_room(rules):
    decision = own_capacity(make_request(), "middel", rules, status({"uvo-rc1": 3}))
    assert decision.outcome == "local" and decision.node == "uvo-rc1"


def test_passes_on_when_home_is_full(rules):
    assert own_capacity(make_request(), "middel", rules, status({"uvo-rc1": 0, "min-rc1": 5})) is None


def test_other_sub_account_of_the_same_legal_person_is_not_home(rules):
    # ministerie and uitvoering are both Staat, but min-rc1 is not uitvoering's home.
    assert own_capacity(make_request(), "middel", rules, status({"min-rc1": 5})) is None


def test_the_kritiek_reserve_is_kept_for_kritiek(rules):
    # uvo-rc1 keeps 1 reserve GPU: with only that one free, batch passes on and kritiek runs.
    assert own_capacity(make_request("batch"), "middel", rules, status({"uvo-rc1": 1})) is None
    assert own_capacity(make_request("kritiek"), "middel", rules, status({"uvo-rc1": 1})).node == "uvo-rc1"


def test_a_home_node_without_the_model_size_is_skipped(rules):
    # gem-shared hosts no middel model.
    assert own_capacity(make_request(org="gemeenten"), "middel", rules, status({"gem-shared": 2})) is None
