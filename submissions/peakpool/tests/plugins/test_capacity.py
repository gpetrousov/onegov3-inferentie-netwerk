"""Sub-issue: node register and capacity check (admission, reserve window, batch only)."""

import copy
import dataclasses
from datetime import datetime

import pytest

from peakpool.plugins import capacity
from peakpool.plugins.capacity import NodeStatus, window_open
from peakpool.plugins.rules import opened_gpus

from .conftest import SATURDAY_14, WEDNESDAY_10, WEDNESDAY_23, req


def test_register_merges_starter_and_our_flags(rules):
    uvo = rules.nodes["uvo-rc1"]
    assert uvo.gpus == 12 and uvo.owner == "uitvoering" and "dedicated_slice" in uvo.flags
    government = ("min-rc1", "uvo-rc1", "prov-dc1", "gem-shared")
    assert all(rules.node_rules[k].reserve_gpus == 1 for k in government)
    assert rules.node_rules["eu-cloud"].reserve_gpus == 0
    assert rules.node_rules["prov-dc1"].processing_agreements == ["ministerie", "uitvoering"]
    assert all(nr.status == "active" and nr.security_level == "bio2" for nr in rules.node_rules.values())


def test_opened_gpus_round_down(rules):
    """Demo fixture: 6 x 0.40, 12 x 0.25, 4 x 0.40, 2 x 0.30."""
    assert {k: opened_gpus(rules.nodes[k]) for k in ("min-rc1", "uvo-rc1", "prov-dc1", "gem-shared")} == {
        "min-rc1": 2,
        "uvo-rc1": 3,
        "prov-dc1": 1,
        "gem-shared": 0,
    }


def test_admission_demo_step_3(rules):
    r = req()
    allow = capacity.check(r, rules.nodes["prov-dc1"], rules, NodeStatus(WEDNESDAY_10, free_gpus=3))
    assert allow == ("allow", "admission = min(2 free, 1 opened − 0 in use) = 1")  # 3 free minus 1 reserve
    full = capacity.check(r, rules.nodes["min-rc1"], rules, NodeStatus(WEDNESDAY_10, free_gpus=0))
    assert full == ("deny", "no free capacity opened to the network")


def test_guests_never_take_the_kritiek_reserve(rules):
    """Only the reserve GPU is free: a batch guest is refused, a kritiek guest is let in."""
    only_reserve = NodeStatus(WEDNESDAY_10, free_gpus=1)
    assert capacity.check(req(), rules.nodes["uvo-rc1"], rules, only_reserve)[0] == "deny"
    assert capacity.check(req(urgency="kritiek"), rules.nodes["uvo-rc1"], rules, only_reserve)[0] == "allow"


def test_opened_capacity_used_up_by_guests(rules):
    """Demo step 6: prov-dc1 has 2 free GPUs but its one opened GPU is in use."""
    status = NodeStatus(WEDNESDAY_10, free_gpus=2, guest_gpus_in_use=1)
    assert capacity.check(req(), rules.nodes["prov-dc1"], rules, status)[0] == "deny"


@pytest.mark.parametrize(
    "now, urgency, outcome",
    [
        (WEDNESDAY_23, "batch", "allow"),  # inside the window, batch
        (SATURDAY_14, "batch", "allow"),  # weekend
        (WEDNESDAY_10, "batch", "deny"),  # outside the window
        (WEDNESDAY_23, "interactief", "deny"),  # inside the window, but not batch
    ],
)
def test_lent_reserve_only_inside_a_window_and_only_for_batch(rules, now, urgency, outcome):
    """uvo-rc1: opened capacity full, one reserve GPU free."""
    status = NodeStatus(now, free_gpus=1, guest_gpus_in_use=3)
    assert capacity.check(req(urgency=urgency), rules.nodes["uvo-rc1"], rules, status)[0] == outcome


def test_reserve_window_closed_reason(rules):
    status = NodeStatus(WEDNESDAY_10, free_gpus=1, guest_gpus_in_use=3)
    assert capacity.check(req(), rules.nodes["uvo-rc1"], rules, status) == (
        "deny",
        "no free capacity opened to the network; reserve window closed",
    )


def test_reserve_already_lent(rules):
    status = NodeStatus(WEDNESDAY_23, free_gpus=1, guest_gpus_in_use=3, reserve_gpus_lent=1)
    assert capacity.check(req(), rules.nodes["uvo-rc1"], rules, status)[0] == "deny"


def test_window_wraps_over_midnight():
    hours = [(22, 6)]
    assert window_open(datetime(2026, 12, 9, 22, 0), hours, False)
    assert window_open(datetime(2026, 12, 10, 5, 59), hours, False)
    assert not window_open(datetime(2026, 12, 10, 6, 0), hours, False)
    assert not window_open(datetime(2026, 12, 12, 12, 0), hours, False)
    assert window_open(datetime(2026, 12, 13, 12, 0), hours, True)


def test_missing_model_kritiek_guest_rules(rules):
    """Demo step 7b: uvo-rc1, 10% of 12 GPUs = 1 guest kritiek GPU, after the host's own kritiek."""
    k = req(org="provincie", urgency="kritiek", task="analyse")
    uvo = rules.nodes["uvo-rc1"]
    assert capacity.check(k, uvo, rules, NodeStatus(WEDNESDAY_10, free_gpus=1))[0] == "allow"
    assert capacity.check(k, uvo, rules, NodeStatus(WEDNESDAY_10, free_gpus=1, own_kritiek_waiting=1)) == (
        "wait",
        "host's own kritiek first",
    )
    capped = NodeStatus(WEDNESDAY_10, free_gpus=1, kritiek_guest_gpus_in_use=1)
    assert capacity.check(k, uvo, rules, capped) == ("wait", "missing-model kritiek cap reached (1 of 1 GPU)")


def test_status_and_security_level(rules):
    paused = copy.deepcopy(rules)
    paused.node_rules["prov-dc1"] = dataclasses.replace(paused.node_rules["prov-dc1"], status="paused")
    assert capacity.security_check(req(), paused.nodes["prov-dc1"], paused) == ("deny", "node paused")
    low = copy.deepcopy(rules)
    low.node_rules["prov-dc1"] = dataclasses.replace(low.node_rules["prov-dc1"], security_level="none")
    assert capacity.security_check(req(), low.nodes["prov-dc1"], low)[0] == "deny"
    assert capacity.security_check(req(), rules.nodes["prov-dc1"], rules)[0] == "allow"
