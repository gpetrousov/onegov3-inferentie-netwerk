from dataclasses import dataclass
from datetime import datetime

import pytest

from peakpool.contract import LogRecord, Request
from peakpool.log import read_log, write_log
from peakpool.router.home_queue import Job, start
from peakpool.router.route import move_clock, new_state, route

DAY = datetime(2026, 12, 9)


def make_request(rid="r1", data_class="intern", arrival=0.0):
    # 20M in, 2M out on a middel model: 1,920 s on uvo-rc1.
    return Request(rid, "uitvoering", data_class, "batch", "samenvatten", 20_000_000, 2_000_000, arrival)


def test_one_line_once_the_request_has_run(rules):
    state = new_state(rules, DAY)
    route(make_request(), "uitvoering", rules, state)
    assert state.log == []  # not run yet
    move_clock(state, rules, 2000)
    [line] = state.log
    assert (line.decision, line.executing_node, line.size_class) == ("local", "uvo-rc1", "middel")
    assert (line.participant, line.executing_participant) == ("staat", "staat")
    assert line.model == "nl-middel-32b" and "needs a middel model" in line.model_reason
    assert line.ts == "2026-12-09T00:00:00" and line.energy_kwh == pytest.approx(1920 / 3600 * 1.0)


def test_a_request_that_waited_is_logged_with_its_final_placement(rules):
    state = new_state(rules, DAY)
    for i in range(11):  # every non-reserve GPU of uvo-rc1 busy for 100 s
        start(state.queues["uvo-rc1"], Job(make_request(f"busy{i}"), 100), 0.0)
    decision = route(make_request(data_class="vertrouwelijk"), "uitvoering", rules, state)
    assert decision.outcome == "wait"
    move_clock(state, rules, 3000)
    [line] = state.log
    assert line.decision == "local" and "waited in the home queue, then ran at home" in line.routing_reason
    assert line.ts == "2026-12-09T00:01:40"  # started after 100 s


def test_a_refused_request_is_logged_straight_away(rules):
    state = new_state(rules, DAY)
    route(make_request(data_class=None), "uitvoering", rules, state)
    [line] = state.log
    assert line.decision == "refused" and line.executing_node is None and "fail closed" in line.routing_reason


def test_write_and_read_back(rules, tmp_path):
    state = new_state(rules, DAY)
    route(make_request(), "uitvoering", rules, state)
    move_clock(state, rules, 2000)
    path = tmp_path / "log.jsonl"
    write_log(state.log, path, rules)
    assert read_log(path) == state.log


def test_a_record_with_prompt_text_is_refused(rules, tmp_path):
    @dataclass
    class Leaky(LogRecord):
        prompt: str = "Vat dit dossier samen"

    record = Leaky("r1", "2026-12-09T00:00:00", "uitvoering", "staat", "intern", "batch", "chat", "local", "")
    with pytest.raises(ValueError, match="prompt"):
        write_log([record], tmp_path / "log.jsonl", rules)
