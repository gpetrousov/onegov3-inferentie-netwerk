import copy
import dataclasses

from peakpool.contract import Request
from peakpool.router.choose_node import choose_node

# uitvoering's intern batch job on a middel model: 2,400 reference GPU-seconds.
# On prov-dc1 or min-rc1 (speed 1.0) it runs in 2,400 s; at home on uvo-rc1 (speed 1.25) in 1,920 s.


def make_request(max_price_eur=None):
    return Request(
        "r1", "uitvoering", "intern", "batch", "samenvatten", 20_000_000, 2_000_000, 0.0, max_price_eur
    )


def test_moves_when_home_wait_is_long(rules):
    decision = choose_node(make_request(), "middel", ["prov-dc1"], 3600, rules)
    assert decision.outcome == "federated" and decision.node == "prov-dc1"


def test_stays_home_when_the_gain_is_too_small(rules):
    # Home: 300 s wait + 1,920 s run = 2,220 s. prov-dc1: 2,401 s. No gain, so it waits at home.
    decision = choose_node(make_request(), "middel", ["prov-dc1"], 300, rules)
    assert decision.outcome == "wait" and "stays home" in decision.reason


def test_best_node_is_the_fastest(rules):
    # uvo-rc1 (speed 1.25) beats prov-dc1 (1.0), here seen from ministerie.
    request = dataclasses.replace(make_request(), requesting_org="ministerie")
    assert choose_node(request, "middel", ["prov-dc1", "uvo-rc1"], 3600, rules).node == "uvo-rc1"


def test_tie_broken_by_fewer_pauses(rules):
    paused = copy.deepcopy(rules)
    paused.node_rules["min-rc1"] = dataclasses.replace(paused.node_rules["min-rc1"], pauses_this_month=3)
    assert choose_node(make_request(), "middel", ["min-rc1", "prov-dc1"], 3600, paused).node == "prov-dc1"


def test_max_price_filters_nodes_out(rules):
    # 2,400 s costs 1.60 EUR on min-rc1 (2.40/h) and 1.73 EUR on prov-dc1 (2.60/h).
    assert choose_node(make_request(1.65), "middel", ["prov-dc1", "min-rc1"], 3600, rules).node == "min-rc1"
    assert choose_node(make_request(1.00), "middel", ["prov-dc1", "min-rc1"], 3600, rules) is None
