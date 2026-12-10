"""The occupancy table matches the decisions in the log, in one process and over HTTP. SIMULATED."""

from inferentienet.httpjson import request_json
from test_gateway import gateways, send
from test_route import DAY, fill, make_request

from peakpool.occupancy import rows_from_gateways, rows_from_state, table
from peakpool.router.route import new_state, route


def test_in_process_the_table_shows_where_the_work_went(rules):
    state = new_state(rules, DAY)
    fill(state.queues["uvo-rc1"], "uitvoering", 12, 3600)
    fill(state.queues["min-rc1"], "ministerie", 6, 3600)
    assert rows_from_state(state, rules)["prov-dc1"]["guest_gpus_in_use"] == 0
    decision = route(make_request(), "uitvoering", rules, state)
    rows = rows_from_state(state, rules)
    assert rows[decision.node]["guest_gpus_in_use"] == 1
    assert "eu-cloud" not in rows  # external providers are not network nodes
    assert table(rows).startswith("SIMULATED")


def test_over_http_the_table_matches_the_log(rules):
    gws, clock = gateways(rules)
    urls = [gw.url for gw in gws.values()]
    request_json(f"{gws['uitvoering'].url}/v1/simulate/busy", {"gpus": 12, "seconds": 3600})
    request_json(f"{gws['ministerie'].url}/v1/simulate/busy", {"gpus": 6, "seconds": 3600})
    before = rows_from_gateways(urls)
    assert before["uvo-rc1"]["free_gpus"] == 0 and before["prov-dc1"]["guest_gpus_in_use"] == 0

    send(gws["uitvoering"])
    assert rows_from_gateways(urls)["prov-dc1"]["guest_gpus_in_use"] == 1  # the move, before it is done

    clock[0] += 3600
    gws["provincie"].tick()
    (line,) = request_json(f"{gws['uitvoering'].url}/v1/log")[1]["log"]
    assert line["executing_node"] == "prov-dc1"
    assert rows_from_gateways(urls)["prov-dc1"]["guest_gpus_in_use"] == 0  # done: the guest GPU is free again
