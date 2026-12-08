from datetime import datetime

from peakpool.contract import Request
from peakpool.plugins.capacity import NodeStatus
from peakpool.router.eligible_nodes import eligible_nodes

WEDNESDAY_10 = datetime(2026, 12, 9, 10, 0)  # reserve windows closed


def make_request(data_class="intern", org="uitvoering"):
    return Request("r1", org, data_class, "batch", "chat", 1_000, 200)


def status(free_gpus):
    """A NodeStatus for every node: the free GPUs given, 0 for the rest."""
    nodes = ["min-rc1", "uvo-rc1", "prov-dc1", "gem-shared", "onderzoek-ai", "eu-cloud"]
    return {node: NodeStatus(WEDNESDAY_10, free_gpus.get(node, 0)) for node in nodes}


def test_demo_step_3_home_full_provincie_takes_it(rules):
    # uitvoering's intern batch job: prov-dc1 has room, min-rc1 is full, gem-shared has no middel model.
    eligible, rejected = eligible_nodes(
        make_request(), "middel", rules, status({"prov-dc1": 3, "gem-shared": 2})
    )
    assert eligible == ["prov-dc1"]
    assert rejected == [
        ("min-rc1", "no free capacity opened to the network"),
        ("gem-shared", "model class middel not hosted"),
    ]


def test_home_and_external_nodes_are_not_considered(rules):
    eligible, rejected = eligible_nodes(make_request(), "middel", rules, status({"prov-dc1": 3}))
    considered = eligible + [node for node, _ in rejected]
    assert "uvo-rc1" not in considered
    assert "eu-cloud" not in considered and "onderzoek-ai" not in considered


def test_bijzonder_passes_nowhere(rules):
    every_node_free = status({"min-rc1": 6, "prov-dc1": 4, "gem-shared": 2})
    eligible, rejected = eligible_nodes(make_request("bijzonder"), "middel", rules, every_node_free)
    assert eligible == []
    assert all(reason == "bijzonder never leaves its owner" for _, reason in rejected)
