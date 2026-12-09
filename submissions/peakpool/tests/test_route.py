import copy
from datetime import datetime

from peakpool.contract import Request
from peakpool.router.home_queue import HomeQueue, Job, advance, home_wait_s, start
from peakpool.router.route import new_state, route, shareable_queued

DAY = datetime(2026, 12, 9)  # a Wednesday; arrival 0 s is midnight, reserve windows don't matter here


def make_request(rid="r1", urgency="batch", data_class="intern", arrival=0.0, org="uitvoering"):
    # 20M in, 2M out on a middel model: 1,920 s on uvo-rc1, 2,400 s on prov-dc1.
    return Request(rid, org, data_class, urgency, "samenvatten", 20_000_000, 2_000_000, arrival)


def fill(queue, owner, gpus, seconds):
    for i in range(gpus):
        start(queue, Job(make_request(f"busy{i}", org=owner), seconds), 0.0)


def test_unknown_data_class_is_refused(rules):
    decision = route(make_request(data_class="geheim"), "uitvoering", rules, new_state(rules, DAY))
    assert decision.outcome == "refused"


def test_runs_at_home_when_there_is_room(rules):
    state = new_state(rules, DAY)
    decision = route(make_request(), "uitvoering", rules, state)
    assert decision.outcome == "local" and decision.node == "uvo-rc1"
    assert len(state.queues["uvo-rc1"].running) == 1


def test_demo_step_3_full_home_moves_to_prov_dc1(rules):
    state = new_state(rules, DAY)
    fill(state.queues["uvo-rc1"], "uitvoering", 12, 3600)  # home full for an hour
    fill(state.queues["min-rc1"], "ministerie", 6, 3600)
    decision = route(make_request(), "uitvoering", rules, state)
    assert decision.outcome == "federated" and decision.node == "prov-dc1"
    assert decision.rejected == [
        ("min-rc1", "no free capacity opened to the network"),
        ("gem-shared", "model class middel not hosted"),
    ]
    assert len(state.queues["prov-dc1"].running) == 1


def test_wait_counts_only_work_ahead_in_queue_order(rules):
    queue = HomeQueue(queued=[Job(make_request("i1", "interactief"), 1100), Job(make_request("b1"), 1100)])
    home = rules.nodes["uvo-rc1"]  # 12 GPUs, 1 reserve: 11 for non-kritiek work
    assert home_wait_s(make_request("b2", arrival=10), queue, home, rules) == 200  # behind i1 and b1
    assert home_wait_s(make_request("i2", "interactief", arrival=10), queue, home, rules) == 100  # behind i1


def test_only_kritiek_takes_the_reserve_gpu(rules):
    queue = HomeQueue()
    fill(queue, "uitvoering", 11, 3600)
    queue.queued = [Job(make_request("b1"), 60), Job(make_request("k1", "kritiek"), 60)]
    advance(queue, rules.nodes["uvo-rc1"], rules, 0, 10)
    assert [job.request.id for job in queue.queued] == ["b1"]


def full_network(state):
    """Every middel-capable government node busy for an hour."""
    for node_id, owner, gpus in [
        ("uvo-rc1", "uitvoering", 12),
        ("min-rc1", "ministerie", 6),
        ("prov-dc1", "provincie", 4),
    ]:
        fill(state.queues[node_id], owner, gpus, 3600)


def test_no_room_in_the_network_goes_to_eu_cloud(rules):
    state = new_state(rules, DAY)
    full_network(state)
    decision = route(make_request(), "uitvoering", rules, state)
    assert decision.outcome == "external" and decision.node == "eu-cloud"
    assert "own contract of uitvoering" in decision.reason


def no_external(rules):
    """A copy of the rules in which no organisation has an external contract."""
    rules = copy.deepcopy(rules)
    rules.node_rules["eu-cloud"].procurement_contracts = []
    return rules


def test_eu_cloud_is_assumed_to_always_have_capacity(rules):
    state = new_state(rules, DAY)
    full_network(state)
    fill(state.queues["eu-cloud"], None, 32, 3600)  # every eu-cloud GPU busy: it still takes the work
    decision = route(make_request(), "uitvoering", rules, state)
    assert decision.outcome == "external" and decision.node == "eu-cloud"


def test_no_external_contract_means_waiting_in_the_home_queue(rules):
    rules = no_external(rules)
    state = new_state(rules, DAY)
    full_network(state)
    decision = route(make_request(), "uitvoering", rules, state)
    assert decision.outcome == "wait" and len(state.queues["uvo-rc1"].queued) == 1


def test_vertrouwelijk_never_goes_external(rules):
    state = new_state(rules, DAY)
    full_network(state)
    decision = route(make_request(data_class="vertrouwelijk"), "uitvoering", rules, state)
    assert decision.outcome == "wait"
    assert ("eu-cloud", "vertrouwelijk never goes to an external provider") in decision.rejected


def test_kritiek_without_room_waits_at_home(rules):
    state = new_state(rules, DAY)
    fill(state.queues["uvo-rc1"], "uitvoering", 12, 3600)
    decision = route(make_request(urgency="kritiek"), "uitvoering", rules, state)
    assert decision.outcome == "wait" and len(state.queues["uvo-rc1"].queued) == 1


def test_never_dropped_waits_at_the_gateway_until_room(rules):
    # gemeenten have no middel model at home: the request waits on the gateway's waiting list.
    rules = no_external(rules)
    state = new_state(rules, DAY)
    full_network(state)
    decision = route(make_request("g1", org="gemeenten"), "gemeenten", rules, state)
    assert decision.outcome == "wait" and [r.id for r, *_ in state.waiting] == ["g1"]
    route(make_request("later", arrival=3601), "uitvoering", rules, state)  # an hour later: room again
    assert state.waiting == []


def kritiek_analysis(rid="k1", data_class="vertrouwelijk"):
    """provincie's kritiek analysis on a groot model, which prov-dc1 does not host (demo step 7b)."""
    return Request(rid, "provincie", data_class, "kritiek", "analyse", 8_000, 1_500)


def test_kritiek_with_a_missing_model_goes_to_uvo_rc1(rules):
    decision = route(kritiek_analysis(), "provincie", rules, new_state(rules, DAY))
    assert decision.outcome == "federated" and decision.node == "uvo-rc1"
    assert decision.reason.startswith("kritiek missing-model exception")


def test_kritiek_guests_stay_within_ten_percent_of_the_host(rules):
    state = new_state(rules, DAY)
    route(kritiek_analysis("k1"), "provincie", rules, state)
    decision = route(kritiek_analysis("k2"), "provincie", rules, state)  # uvo-rc1: 10% of 12 GPUs = 1
    assert decision.outcome == "wait"
    assert ("uvo-rc1", "missing-model kritiek cap reached (1 of 1 GPU)") in decision.rejected


def test_the_hosts_own_kritiek_goes_first(rules):
    state = new_state(rules, DAY)
    state.queues["uvo-rc1"].queued.append(Job(make_request("own", "kritiek"), 60))
    decision = route(kritiek_analysis(), "provincie", rules, state)
    assert decision.outcome == "wait" and ("uvo-rc1", "host's own kritiek first") in decision.rejected


def test_kritiek_with_a_missing_model_may_go_outside(rules):
    state = new_state(rules, DAY)
    fill(state.queues["uvo-rc1"], "uitvoering", 12, 3600)  # the only government node with a groot model
    decision = route(kritiek_analysis(data_class="openbaar"), "provincie", rules, state)
    assert decision.outcome == "external" and decision.node == "eu-cloud"


def test_start_mode_kritiek_is_refused_with_the_reason(rules):
    no_nodes = copy.deepcopy(rules)
    no_nodes.nodes = {k: n for k, n in no_nodes.nodes.items() if n.owner != "gemeenten"}
    decision = route(
        make_request(urgency="kritiek", org="gemeenten"), "gemeenten", no_nodes, new_state(no_nodes, DAY)
    )
    assert decision.outcome == "refused" and "start mode" in decision.reason


def test_displacement_moves_intern_out_and_bijzonder_runs_at_home(rules):
    # Demo step 8: uvo-rc1 and the network are full; intern work queues at home ahead of bijzonder work.
    rules = no_external(rules)
    state = new_state(rules, DAY)
    full_network(state)
    intern = route(make_request("intern", "interactief"), "uitvoering", rules, state)
    fiscal = route(make_request("fiscal", "interactief", "bijzonder", arrival=1), "uitvoering", rules, state)
    assert intern.outcome == fiscal.outcome == "wait"

    del state.queues["prov-dc1"].running[:2]  # prov-dc1 has room again (one GPU above its reserve)
    route(make_request("later", "interactief", arrival=2), "uitvoering", rules, state)  # the clock moves
    moved = state.queues["prov-dc1"].running[-1]
    assert moved.request.id == "intern"
    assert moved.decision.reason.startswith("moved out of the home queue (displacement)")
    assert [job.request.id for job in state.queues["uvo-rc1"].queued][0] == "fiscal"  # first at home

    route(make_request("much-later", arrival=3601), "uitvoering", rules, state)  # home GPUs free
    assert any(job.request.id == "fiscal" for job in state.queues["uvo-rc1"].running)


def test_only_intern_and_openbaar_are_displaced(rules):
    rules = no_external(rules)
    state = new_state(rules, DAY)
    full_network(state)
    for rid, data_class in [("o", "openbaar"), ("i", "intern"), ("v", "vertrouwelijk"), ("b", "bijzonder")]:
        route(make_request(rid, "interactief", data_class), "uitvoering", rules, state)
    assert sorted(r.id for r, *_ in shareable_queued(state, rules)) == ["i", "o"]
    assert sorted(job.request.id for job in state.queues["uvo-rc1"].queued) == ["b", "v"]
