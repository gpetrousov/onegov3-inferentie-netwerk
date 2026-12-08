"""Sub-issue: urgency classes and queue order. Also minimum gain and the kritiek rule."""

import copy

from peakpool.plugins import urgency

from .conftest import req


def test_queue_orders_by_urgency_then_arrival(rules):
    q = [
        req(rid="b1", urgency="batch", arrival=1),
        req(rid="i1", urgency="interactief", arrival=5),
        req(rid="k1", urgency="kritiek", arrival=9),
        req(rid="b0", urgency="batch", arrival=0),
        req(rid="i0", urgency="interactief", arrival=2),
    ]
    assert [r.id for r in urgency.queue_order(q, rules)] == ["k1", "i0", "i1", "b0", "b1"]


def test_settlement_track_and_credit_balance_never_change_the_order(rules):
    """gemeenten is on the money track, staat on the credit track. Swap the tracks in a copy of the register:
    the order stays the same, because queue_order reads only urgency and arrival, never track or balance."""
    q = [
        req(rid="money", org="gemeenten", urgency="batch", arrival=0),
        req(rid="credit", org="uitvoering", urgency="batch", arrival=1),
    ]
    rich = copy.deepcopy(rules)
    rich.participants["staat"].track = "money"
    rich.participants["gemeenten"].track = "credit"
    expected = ["money", "credit"]
    assert [r.id for r in urgency.queue_order(q, rules)] == expected
    assert [r.id for r in urgency.queue_order(q, rich)] == expected


def test_no_surcharge_or_discount_per_class(rules):
    assert rules.price_multiplier == {"kritiek": 1.0, "interactief": 1.0, "batch": 1.0}


def test_node_accepts_only_its_published_tiers(rules):
    """Demo step 7b: gem-shared does not accept kritiek from others."""
    r = req(org="provincie", urgency="kritiek", task="analyse")
    assert urgency.tier_check(r, rules.nodes["gem-shared"], rules) == ("deny", "tier kritiek not accepted")
    assert urgency.tier_check(r, rules.nodes["uvo-rc1"], rules)[0] == "allow"


def test_min_gain_per_urgency(rules):
    assert urgency.gain_is_enough("batch", 600, rules)[0] is True
    assert urgency.gain_is_enough("batch", 599, rules)[0] is False
    assert urgency.gain_is_enough("interactief", 2, rules)[0] is True
    assert urgency.gain_is_enough("interactief", 1.5, rules)[0] is False
    assert urgency.gain_is_enough("kritiek", 10_000, rules)[0] is False


def test_kritiek_stays_home_when_own_model_exists(rules):
    """Demo step 7a: capacity shortage is never a reason."""
    ok, reason = urgency.kritiek_may_leave(req(org="uitvoering", urgency="kritiek"), "middel", rules)
    assert ok is False and reason.startswith("kritiek stays home")


def test_kritiek_missing_model_exception(rules):
    """Demo step 7b: provincie has no groot model."""
    ok, reason = urgency.kritiek_may_leave(
        req(org="provincie", urgency="kritiek", task="analyse"), "groot", rules
    )
    assert ok is True and "kritiek missing-model exception" in reason


def test_kritiek_without_own_nodes_stays_outside_the_network(rules):
    no_nodes = copy.deepcopy(rules)
    no_nodes.nodes = {k: n for k, n in no_nodes.nodes.items() if n.owner != "gemeenten"}
    ok, reason = urgency.kritiek_may_leave(req(org="gemeenten", urgency="kritiek"), "groot", no_nodes)
    assert ok is False and reason.startswith("start mode")


def test_non_kritiek_is_not_held_by_the_kritiek_rule(rules):
    assert urgency.kritiek_may_leave(req(urgency="batch"), "middel", rules)[0] is True
