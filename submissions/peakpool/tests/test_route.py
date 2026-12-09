from datetime import datetime

from peakpool.contract import Request
from peakpool.router.home_queue import HomeQueue, Job, advance, home_wait_s, start
from peakpool.router.route import new_state, route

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
