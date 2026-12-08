"""The shared contract: types, the two interfaces, the log line, and the test world."""

import json

import pytest

from peakpool.contract import (
    Check,
    CheckResult,
    Decision,
    LogRecord,
    Node,
    Params,
    Rejection,
    Request,
    ReserveWindow,
    RoutingState,
    RoutingStep,
    combine,
)


def req(**overrides) -> Request:
    base = dict(
        id="r1",
        requesting_org="uitvoering",
        data_class="intern",
        urgency="batch",
        task_type="samenvatten",
        tokens_in=20_000,
        tokens_out=2_000,
    )
    return Request(**{**base, **overrides})


# --- the test world ---------------------------------------------------------------------------------


def test_world_loads(world):
    assert set(world.participants) == {"staat", "provincie", "gemeenten"}
    assert world.participants["staat"].sub_accounts == ("ministerie", "uitvoering")
    assert {"min-rc1", "uvo-rc1", "prov-dc1", "gem-shared", "eu-cloud"} == set(world.nodes)


def test_every_owned_node_maps_to_a_participant(world):
    for node in world.nodes.values():
        if node.owner is not None:
            assert world.participant_of(node.owner)


def test_sub_accounts_share_one_participant(world):
    assert world.participant_of("ministerie") is world.participant_of("uitvoering")
    with pytest.raises(KeyError):
        world.participant_of("onderzoek-ai")


def test_test_world_matches_the_starter_network(world):
    from inferentienet.model import load_world

    starter = load_world().network
    for node in world.nodes.values():
        site = starter.sites[node.id]
        assert (node.owner, node.gpus, node.models) == (site.owner, site.gpus, site.models)


# --- check results ----------------------------------------------------------------------------------


def test_check_result_unpacks_as_a_tuple():
    outcome, reason = CheckResult("wait", "reserve window closed")
    assert (outcome, reason) == ("wait", "reserve window closed")


@pytest.mark.parametrize("bad", [dict(outcome="ok", reason="x"), dict(outcome="allow", reason="")])
def test_check_result_rejects_unknown_outcome_and_empty_reason(bad):
    with pytest.raises(ValueError):
        CheckResult(**bad)


def test_combine_deny_beats_wait_beats_allow():
    allow, wait, deny = CheckResult("allow", "a"), CheckResult("wait", "w"), CheckResult("deny", "d")
    assert combine([allow, wait, deny]) is deny
    assert combine([allow, wait]) is wait
    assert combine([allow, allow]).outcome == "allow"


def test_combine_fails_closed_without_checks():
    assert combine([]).outcome == "deny"


# --- the two interfaces -----------------------------------------------------------------------------


def test_a_check_has_the_agreed_shape(world):
    def model_present(request: Request, node: Node, params: Params) -> CheckResult:
        if "nl-groot-moe" in node.models:
            return CheckResult("allow", f"{node.id} hosts the model", "model_present")
        return CheckResult("deny", f"{node.id} does not host the model", "model_present")

    check: Check = model_present
    assert check(req(), world.nodes["uvo-rc1"], world.params).outcome == "allow"
    assert check(req(), world.nodes["prov-dc1"], world.params).outcome == "deny"


def test_a_routing_step_decides_or_passes_on(world):
    def fail_closed(request: Request, state: RoutingState) -> Decision | None:
        if request.data_class not in ("openbaar", "intern", "vertrouwelijk", "bijzonder"):
            return Decision("refused", f"unknown data class {request.data_class!r} (fail closed)")
        return None

    step: RoutingStep = fail_closed
    assert step(req(data_class=None), world).outcome == "refused"
    assert step(req(), world) is None


# --- decisions --------------------------------------------------------------------------------------


def test_decision_needs_a_node_exactly_when_work_runs():
    Decision("federated", "home full", node="prov-dc1")
    Decision("wait", "bijzonder stays at home")
    with pytest.raises(ValueError):
        Decision("local", "no node given")
    with pytest.raises(ValueError):
        Decision("wait", "a node given", node="min-rc1")


def test_reserve_window_wraps_midnight():
    night = ReserveWindow(22, 6)
    assert night.contains(23) and night.contains(2) and not night.contains(12)
    assert ReserveWindow(8, 20).contains(12) and not ReserveWindow(8, 20).contains(21)


# --- the log line -----------------------------------------------------------------------------------


def test_log_record_is_one_json_line_and_round_trips():
    record = LogRecord(
        request_id="r1",
        ts="2026-12-10T10:15:00Z",
        requesting_org="uitvoering",
        participant="staat",
        data_class="intern",
        urgency="batch",
        task_type="samenvatten",
        decision="federated",
        routing_reason="home full; earliest completion at prov-dc1",
        executing_node="prov-dc1",
        executing_participant="provincie",
        size_class="groot",
        model="nl-groot-moe",
        rejected_nodes=(Rejection("gem-shared", "deny", "model not hosted"),),
        tokens_in=20_000_000,
        tokens_out=2_000_000,
        credits=2.92,
    )
    line = record.to_json()
    assert "\n" not in line
    data = json.loads(line)
    assert data["simulated"] is True
    assert data["rejected_nodes"] == [{"node": "gem-shared", "outcome": "deny", "reason": "model not hosted"}]
    assert not {"prompt", "output", "messages"} & set(data)
    assert LogRecord.from_json(line) == record
