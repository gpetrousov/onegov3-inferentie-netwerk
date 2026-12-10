"""The gateways over HTTP on free local ports, with a hand-moved clock. SIMULATED."""

from inferentienet.httpjson import request_json
from test_route import DAY

from peakpool.gateway import start_all

TEN_AM = 10 * 3600.0
LONG_SUMMARY = {"messages": [{"role": "user", "content": "x" * 80_000}], "max_tokens": 2_000}  # middel


def gateways(rules):
    clock = [TEN_AM]
    return start_all(rules, 0, DAY, lambda: clock[0]), clock


def send(gw, data_class="intern", urgency="batch"):
    headers = {"X-Urgency": urgency, "X-Task": "samenvatten"}
    if data_class:
        headers["X-Data-Class"] = data_class
    return request_json(f"{gw.url}/v1/chat/completions", LONG_SUMMARY, headers)[:2]


def test_demo_intern_batch_crosses_to_provincie_and_is_logged_when_done(rules):
    gws, clock = gateways(rules)
    request_json(f"{gws['uitvoering'].url}/v1/simulate/busy", {"gpus": 12, "seconds": 3600})
    request_json(f"{gws['ministerie'].url}/v1/simulate/busy", {"gpus": 6, "seconds": 3600})

    status, body = send(gws["uitvoering"])
    assert status == 202 and body["routing"]["outcome"] == "federated"
    assert body["routing"]["node"] == "prov-dc1"
    prov = request_json(f"{gws['provincie'].url}/federation/v1/status")[1]["nodes"]["prov-dc1"]
    assert prov["guest_gpus_in_use"] == 1

    clock[0] += 3600  # the work is done at provincie, which reports it back
    gws["provincie"].tick()
    lines = request_json(f"{gws['uitvoering'].url}/v1/log")[1]["log"]
    assert len(lines) == 1
    line = lines[0]
    assert line["executing_node"] == "prov-dc1" and line["routing_reason"].startswith("prov-dc1 finishes")
    assert ["min-rc1", "no free capacity opened to the network"] in line["rejected_nodes"]


def test_guest_work_finished_by_a_status_call_is_still_reported(rules):
    """README walk-through: reading the status between ticks must not lose the done report."""
    gws, clock = gateways(rules)
    request_json(f"{gws['uitvoering'].url}/v1/simulate/busy", {"gpus": 12, "seconds": 3600})
    request_json(f"{gws['ministerie'].url}/v1/simulate/busy", {"gpus": 6, "seconds": 3600})
    assert send(gws["uitvoering"])[1]["routing"]["node"] == "prov-dc1"

    clock[0] += 3600
    request_json(f"{gws['provincie'].url}/federation/v1/status")  # finishes the guest job before the tick
    gws["provincie"].tick()
    lines = request_json(f"{gws['uitvoering'].url}/v1/log")[1]["log"]
    assert [line["executing_node"] for line in lines] == ["prov-dc1"]


def test_no_data_class_is_refused_and_logged(rules):
    gws, _ = gateways(rules)
    status, body = send(gws["uitvoering"], data_class=None)
    assert status == 400 and "fail closed" in body["error"]["message"]
    assert len(request_json(f"{gws['uitvoering'].url}/v1/log")[1]["log"]) == 1


def test_receiving_node_says_no_when_full(rules):
    gws, _ = gateways(rules)
    request_json(f"{gws['provincie'].url}/v1/simulate/busy", {"gpus": 4, "seconds": 3600})
    status, body, _ = request_json(
        f"{gws['provincie'].url}/federation/v1/chat/completions",
        LONG_SUMMARY,
        {
            "X-Origin-Org": "uitvoering",
            "X-Target-Node": "prov-dc1",
            "X-Data-Class": "intern",
            "X-Urgency": "batch",
            "X-Task": "samenvatten",
            "X-Request-Id": "r1",
            "X-Callback": "http://x",
        },
    )
    assert status == 429 and body["error"]["message"]
