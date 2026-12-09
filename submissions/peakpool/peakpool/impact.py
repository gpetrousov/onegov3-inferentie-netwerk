"""PeakPool's displacement rule in the starter simulator, to measure its impact. SIMULATED.

We reuse the starter simulator (tooling/inferentienet/simulate.py) and its coordinated router unchanged.
PeakPool adds one rule on top, plus the vertrouwelijk rule from rules/nodes.yaml:

  Displacement (process-logic.md; governance.md, routing steps 4 and 5). Time-sensitive intern and
  openbaar work (not kritiek) moves to the open site with the earliest expected completion, if that
  finishes at least min_gain_s (rules/parameters.yaml) sooner than at home.
  The home GPUs then stay free for bijzonder work, which never leaves.
  Receivers keep the starter's protection (utilisation cap, max_external_share, switching toll).

  Vertrouwelijk (governance.md, point 10). It may run at another organisation only on a node with a
  dedicated slice (rules/nodes.yaml, dedicated_slice) and a processing agreement with the requester.

Everything else (kritiek stays home, batch, bijzonder) is the starter's coordinated mode.

    python -m peakpool.impact --scenario piek-uitvoering
    python -m peakpool.impact --scenario drukke-dag
"""

from __future__ import annotations

import argparse
import dataclasses

from inferentienet import simulate
from inferentienet.model import RELATION_PATH, World, load_world
from inferentienet.router import route as starter_route

from peakpool.plugins.rules import Rules, load_rules
from peakpool.router.route import DISPLACEABLE


def _may_host_vertrouwelijk(site_id: str, org: str, rules: Rules) -> bool:
    nr = rules.node_rules.get(site_id)
    return nr is not None and nr.dedicated_slice and org in nr.processing_agreements


def make_route(rules: Rules, vertrouwelijk_rule: bool = True):
    """A route() with the starter's signature: coordinated mode plus PeakPool's displacement rule.

    vertrouwelijk_rule=False leaves vertrouwelijk as in the starter, to measure displacement on its own.
    """

    def allowed(c, req) -> bool:
        if not vertrouwelijk_rule or req.data_class != "vertrouwelijk" or c.relation == "eigen":
            return True
        return c.relation == "federatie" and _may_host_vertrouwelijk(c.site, req.org, rules)

    def route(req, snapshots, world: World, mode=None, exclude=()):
        decision = starter_route(req, snapshots, world, mode="coordinated", exclude=exclude)
        decision.mode = "peakpool"
        tier = world.policy.tiers[req.tier]

        # Vertrouwelijk: only on a node with a dedicated slice and a processing agreement, else wait.
        if decision.site and not any(
            c.site == decision.site and allowed(c, req) for c in decision.candidates
        ):
            options = [
                c
                for c in decision.candidates
                if c.eligible and allowed(c, req) and (c.relation == "eigen" or not c.protected)
            ]
            if not options:
                return dataclasses.replace(
                    decision,
                    outcome="uitgesteld",
                    site=None,
                    model=None,
                    relation=None,
                    steps=[*decision.steps, "PeakPool: no node with a dedicated slice and agreement: waits."],
                )
            best = min(options, key=lambda c: (c.expected_s, c.cost_eur, c.site))
            return _move(decision, best, tier, "vertrouwelijk needs a dedicated slice and an agreement")

        # Displacement applies only to time-sensitive intern and openbaar work that the starter keeps home.
        if (
            tier.objective != "time"
            or req.tier == "kritiek"
            or req.data_class not in DISPLACEABLE
            or decision.relation != "eigen"
        ):
            return decision
        # TODO(review #68): a second copy of displacement, on the starter's router. It decides at arrival,
        # because the starter has no home queue; our router (#25, router/route.py) also moves queued work.
        home = next(c for c in decision.candidates if c.site == decision.site)
        min_gain = rules.params["min_gain_s"][req.tier]
        movers = [
            c
            for c in decision.candidates
            if c.eligible
            and c.relation != "eigen"
            and not c.protected
            and c.expected_s + min_gain <= home.expected_s
            and allowed(c, req)
        ]
        if not movers:
            return decision
        best = min(movers, key=lambda c: (c.expected_s, c.cost_eur, c.site))
        return _move(
            decision,
            best,
            tier,
            f"displacement: {best.site} finishes at least {min_gain:g} s sooner than home, so this "
            f"{req.data_class} work moves there and frees home GPUs for bijzonder work",
        )

    return route


def _move(decision, cand, tier, why: str):
    return dataclasses.replace(
        decision,
        outcome=RELATION_PATH[cand.relation],
        site=cand.site,
        model=cand.model,
        relation=cand.relation,
        work_s=cand.work_s,
        est_delay_s=cand.est_delay_s,
        cost_eur=cand.cost_eur,
        within_norm=cand.est_delay_s <= tier.max_delay_s,
        steps=[*decision.steps, f"PeakPool: {why}."],
    )


def run(scenario: str, vertrouwelijk_rule: bool = True, world: World | None = None) -> dict:
    """Run the starter simulator with PeakPool's route() swapped in, and return its summary."""
    world = world or load_world()
    original = simulate.route
    simulate.route = make_route(load_rules(world=world), vertrouwelijk_rule)
    try:
        result = simulate.run(world, scenario, "coordinated")
    finally:
        simulate.route = original
    return result.summary


COLUMNS = {
    "naive": "starter, naive",
    "coordinated": "starter, coordinated",
    "displacement": "+ displacement",
    "peakpool": "+ vertrouwelijk rule",
}


def compare(scenario: str) -> dict[str, dict]:
    world = load_world()
    return {
        "naive": simulate.run(world, scenario, "naive").summary,
        "coordinated": simulate.run(world, scenario, "coordinated").summary,
        "displacement": run(scenario, False, world),
        "peakpool": run(scenario, True, world),
    }


def print_table(scenario: str, runs: dict[str, dict]) -> None:
    def pct(v):
        return "-" if v is None else f"{v:.0%}"

    def row(label, values):
        print(f"  {label:26}" + "".join(f"{v:>22}" for v in values))

    print(f"SIMULATED. Starter simulator, scenario '{scenario}'.\n")
    row("", COLUMNS.values())
    row("work within its norm", [pct(r["totals"]["within_norm_share"]) for r in runs.values()])
    row("work run elsewhere", [pct(r["totals"]["migrated_work_share"]) for r in runs.values()])
    row("unfinished chunks", [str(r["totals"]["unfinished_chunks"]) for r in runs.values()])
    print("  (unfinished work is not counted in the percentages: the starter's summary skips it)")
    print("\n  Own users (kritiek + interactief) at their own site, within norm")
    for site in runs["naive"]["sites"]:
        row(site, [pct(r["sites"][site]["own_users_within_norm_share"]) for r in runs.values()])
    print("\n  Organisation/tier, work within norm wherever it ran")
    for key in runs["naive"]["org_tier"]:
        row(key, [pct(r["org_tier"].get(key, {}).get("within_norm_share")) for r in runs.values()])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--scenario", default="piek-uitvoering")
    args = parser.parse_args(argv)
    print_table(args.scenario, compare(args.scenario))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
