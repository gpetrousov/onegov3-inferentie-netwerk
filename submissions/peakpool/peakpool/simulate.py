"""Before and after: a starter scenario with every organisation on its own, then with PeakPool routing.

    uv run python -m peakpool.simulate --scenario piek-uitvoering

The demand comes from the starter (data/demand, data/scenarios.yaml), split into chunks of at most
300 reference GPU-seconds like the starter's simulator does. Availability overlays are ignored.
Fictitious organisations, simulated numbers.
"""

import argparse
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from inferentienet import catalog
from inferentienet.model import load_world
from inferentienet.simulate import apply_overlays, make_chunks, scenario_by_id

from peakpool.contract import Request
from peakpool.plugins.rules import load_rules
from peakpool.router.route import move_clock, new_state, route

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
    """Waits in seconds per group, plus how many requests moved and how many were never run."""
    rules = load_rules()
    state = new_state(rules, DAY)
    moved = 0
    for request in demand(scenario_id):
        decision = route(request, request.requesting_org, rules, state, federation)
        moved += decision.outcome == "federated"
    move_clock(state, rules, 7 * 86400)  # let everything queued finish

    waits = defaultdict(list)
    for queue in state.queues.values():
        for job in queue.done:
            waits[group(job.request)].append(job.started_s - job.request.arrival_s)
    return {"waits": waits, "moved": moved}


def group(request: Request) -> str:
    leaves = "must stay home" if request.data_class == "bijzonder" else "may move"
    return f"{request.urgency:<11} {leaves}"


def p95(values: list[float]) -> float:
    return sorted(values)[int(0.95 * (len(values) - 1))]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--scenario", default="piek-uitvoering")
    scenario = parser.parse_args().scenario

    before, after = simulate(scenario, False), simulate(scenario, True)
    print(f"Scenario {scenario}: waits for a GPU in minutes, home only -> PeakPool (simulated)\n")
    print(f"{'group':<27}{'jobs':>6}{'mean before':>13}{'mean after':>12}{'p95 before':>12}{'p95 after':>11}")
    for key in sorted(before["waits"]):
        b, a = before["waits"][key], after["waits"][key]
        print(
            f"{key:<27}{len(b):>6}{sum(b) / len(b) / 60:>13.1f}{sum(a) / len(a) / 60:>12.1f}"
            f"{p95(b) / 60:>12.1f}{p95(a) / 60:>11.1f}"
        )
    total = len(demand(scenario))
    for name, result in (("home only", before), ("PeakPool", after)):
        run = sum(len(w) for w in result["waits"].values())
        print(f"\n{name}: {run} of {total} jobs ran, {result['moved']} moved to another node", end="")
    print()


if __name__ == "__main__":
    main()
