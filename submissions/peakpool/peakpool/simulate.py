"""Before and after: a starter scenario with every organisation on its own, then with PeakPool routing.

    uv run python -m peakpool.simulate --scenario piek-uitvoering --log peakpool-log.jsonl

The demand comes from the starter (data/demand, data/scenarios.yaml), split into chunks of at most
300 reference GPU-seconds like the starter's simulator does. Availability overlays are ignored.
Fictitious organisations, simulated numbers.
"""

import argparse
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from inferentienet import catalog
from inferentienet.model import load_world
from inferentienet.simulate import apply_overlays, make_chunks, scenario_by_id

from peakpool.contract import Request
from peakpool.log import write_log
from peakpool.plugins.rules import load_rules
from peakpool.router.route import move_clock, new_state, route, route_waiting

DAY = datetime(2026, 12, 9)  # a Wednesday


def demand(scenario_id: str) -> list[Request]:
    scenario = scenario_by_id(scenario_id)
    rows, _ = apply_overlays(catalog.read_demand(Path(scenario["demand"])), scenario["overlays"])
    requests = []
    for slot, chunks in sorted(make_chunks(rows, load_world(), 300.0).items()):
        for chunk in chunks:
            r = chunk.request
            request = Request(chunk.chunk_id, r.org, r.data_class, r.tier, r.task, r.tokens_in, r.tokens_out)
            request.arrival_s, request.requests = slot * 900.0, r.requests
            requests.append(request)
    return requests


def simulate(scenario_id: str, federation: bool) -> dict:
    """Waits in seconds per group, first decisions, euros paid to eu-cloud, requests that never ran."""
    rules = load_rules()
    state = new_state(rules, DAY)
    outcomes = Counter()
    for request in demand(scenario_id):
        retry_until(state, rules, federation, request.arrival_s, step_s=60)
        outcomes[route(request, request.requesting_org, rules, state, federation).outcome] += 1
    retry_until(state, rules, federation, 2 * 86400, step_s=60)  # let everything queued or waiting finish
    retry_until(state, rules, federation, 7 * 86400, step_s=900)

    waits = defaultdict(list)
    for queue in state.queues.values():
        for job in queue.done:
            waits[group(job.request)].append(job.started_s - job.request.arrival_s)
    eu_cloud = rules.nodes["eu-cloud"].tariff_eur_per_gpu_hour
    paid = sum(job.run_s / 3600 * eu_cloud for job in state.queues["eu-cloud"].done)
    return {
        "waits": waits,
        "outcomes": outcomes,
        "paid_eur": paid,
        "never_ran": len(state.waiting),
        "log": state.log,
    }


def retry_until(state, rules, federation: bool, to_s: float, step_s: float) -> None:
    """A gateway retries its waiting list every step_s seconds, also between arrivals."""
    while state.clock_s + step_s < to_s:
        move_clock(state, rules, state.clock_s + step_s)
        route_waiting(state, rules, federation)


def group(request: Request) -> str:
    leaves = "must stay home" if request.data_class == "bijzonder" else "may move"
    return f"{request.urgency:<11} {leaves}"


def p95(values: list[float]) -> float:
    return sorted(values)[int(0.95 * (len(values) - 1))]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--scenario", default="piek-uitvoering")
    parser.add_argument("--log", type=Path, help="write the PeakPool run's decision log here (JSON lines)")
    args = parser.parse_args()
    scenario = args.scenario

    before, after = simulate(scenario, False), simulate(scenario, True)
    print(f"Scenario {scenario}: waits for a GPU in minutes, home only -> PeakPool (simulated)\n")
    print(
        f"{'group':<27}{'jobs ran':>12}{'mean bef.':>11}{'mean after':>12}{'p95 before':>12}{'p95 after':>11}"
    )
    for key in sorted(before["waits"]):
        b, a = before["waits"][key], after["waits"][key]
        print(
            f"{key:<27}{f'{len(b)} / {len(a)}':>12}{sum(b) / len(b) / 60:>11.1f}{sum(a) / len(a) / 60:>12.1f}"
            f"{p95(b) / 60:>12.1f}{p95(a) / 60:>11.1f}"
        )
    total = len(demand(scenario))
    for name, result in (("home only", before), ("PeakPool", after)):
        ran = sum(len(w) for w in result["waits"].values())
        o = result["outcomes"]
        print(f"\n{name}: {ran} of {total} jobs ran, {result['never_ran']} still waiting at the end")
        print(
            f"  first decision: {o['local']} local, {o['federated']} federated, {o['external']} external,",
            end="",
        )
        print(f" {o['wait']} wait; EUR {result['paid_eur']:.2f} paid to eu-cloud")

    if args.log:
        write_log(after["log"], args.log, load_rules())
        print(f"\nWrote {len(after['log'])} log lines to {args.log}")


if __name__ == "__main__":
    main()
