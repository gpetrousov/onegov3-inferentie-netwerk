"""The core demo, steps 0 to 6 of docs/demo-script.md, with one command. SIMULATED.

    python -m peakpool.demo

Runs the routing pipeline in one process on a fixed simulated clock (a Wednesday, 09:59 to 14:00), so two
runs print the same output. Fictitious roles and the starter's fictitious sites only; every number is
simulated. Step 4 also runs the same morning without federation, to show what the move in step 3 bought.
"""

from datetime import datetime, timedelta

from peakpool.contract import Decision, Request
from peakpool.occupancy import rows_from_state, table
from peakpool.plugins.participants import participant_of
from peakpool.plugins.rules import Rules, load_rules
from peakpool.router.home_queue import Job, start
from peakpool.router.route import State, move_clock, new_state, route, route_waiting
from peakpool.settlement.settle import settle

DAY = datetime(2026, 12, 9)  # a Wednesday: reserve windows (22:00 to 06:00, weekends) are closed


def at(hh: int, mm: int, ss: int = 0) -> float:
    return hh * 3600 + mm * 60 + ss


def clock(seconds: float) -> str:
    return (DAY + timedelta(seconds=seconds)).strftime("%H:%M:%S")


# The core fixture: own work already running at 09:59. node -> the times its GPUs come free.
BUSY_UNTIL = {
    "uvo-rc1": [at(10, 30), at(11, 10), at(11, 45)] + [at(13, 30)] * 9,
    "min-rc1": [at(13, 30)] * 6,
    "prov-dc1": [at(13, 30)],
}

# request, gateway, step. The gateway sets the requesting organisation, never the client.
REQUESTS = [
    (Request("L1", "gemeenten", "openbaar", "interactief", "classificeren", 200_000, 50_000, at(9, 59)), 0),
    (Request("F1", "ministerie", None, "interactief", "classificeren", 0, 0, at(10, 0)), 1),
    (Request("B1", "uitvoering", "bijzonder", "batch", "analyse", 5_000_000, 500_000, at(10, 0, 30)), 2),
    (Request("I1", "uitvoering", "intern", "batch", "samenvatten", 20_000_000, 2_000_000, at(10, 1)), 3),
    (Request("B2", "uitvoering", "bijzonder", "batch", "analyse", 2_000_000, 200_000, at(10, 20)), 4),
]
OCCUPANCY_AT = at(10, 5)
END = at(14, 0)

TITLES = {
    0: "A request runs at home at once",
    1: "No data class: refused (fail closed)",
    2: "bijzonder stays home and waits in the home queue",
    3: "Home full: an intern batch job of uitvoering goes to prov-dc1",
    4: "Displacement: the freed home GPUs run the waiting bijzonder work",
    5: "Tokens become credits; all balances sum to 0",
    6: "Occupancy table for every node",
}
SIMULATED = {
    0: "the request, the gateway and the node.",
    1: "the request and the gateway. Gateway authentication (FSC) is described, not built.",
    2: "the request, the home queue and the seeded busy GPUs.",
    3: "both gateways, the cross-organisation call (M1), node status, token counts; slot claim as a yes/no.",
    4: "seeded job completions on uvo-rc1, the queue, token counts.",
    5: "all token counts and the token table values.",
    6: "every number in the table.",
}


def seed(rules: Rules) -> State:
    state = new_state(rules, DAY)
    state.clock_s = at(9, 59)
    for node_id, until in BUSY_UNTIL.items():
        owner = rules.nodes[node_id].owner
        for i, end in enumerate(until):
            own = Request(f"own-{node_id}-{i}", owner, "intern", "batch", "chat", 0, 0)
            start(state.queues[node_id], Job(own, end - state.clock_s), state.clock_s)
    return state


def run(rules: Rules, federation: bool = True) -> dict:
    """Run the core morning: first decisions, occupancy rows at 10:05, the log and the settlement."""
    state = seed(rules)
    first: dict[str, Decision] = {}
    occupancy = None
    for request, _ in REQUESTS:
        if occupancy is None and request.arrival_s > OCCUPANCY_AT:
            move_clock(state, rules, OCCUPANCY_AT)
            route_waiting(state, rules, federation)
            occupancy = rows_from_state(state, rules)
        first[request.id] = route(request, request.requesting_org, rules, state, federation)
    move_clock(state, rules, END)
    route_waiting(state, rules, federation)
    return {
        "first": first,
        "occupancy": occupancy,
        "log": {r.request_id: r for r in state.log},
        "settlement": settle(state.log, rules),
    }


def show_request(request: Request, first: Decision, line) -> list[str]:
    data_class = request.data_class or "no data class"
    tokens = f"{request.tokens_in:,} in / {request.tokens_out:,} out"
    out = [
        f"  {request.id}: {request.requesting_org}, {data_class}, {request.urgency}, {request.task_type}, "
        f"{tokens}, at {clock(request.arrival_s)}",
        f"  first decision: {first.outcome}" + (f" at {first.node}" if first.node else ""),
    ]
    if line and line.decision != "refused":
        out.append(
            f"  ran: {line.decision} at {line.executing_node}, started {line.ts[11:19]}, model {line.model}"
        )
        out.append(f"  reason: {line.routing_reason}")
        out.append(f"  credits: {line.credits:.4f}")
    else:
        out.append(f"  reason: {first.reason}")
    rejected = (line.rejected_nodes if line else None) or first.rejected
    for node, reason in rejected:
        out.append(f"  rejected {node}: {reason}")
    return out


def sub_accounts(log, result, rules: Rules) -> dict[str, dict[str, float]]:
    """Credit balance per role, for participants with more than one role (the Staat and its sub-accounts)."""
    roles = {}
    for org, participant in rules.org_participant.items():
        roles.setdefault(participant, []).append(org)
    subs = {p: dict.fromkeys(orgs, 0.0) for p, orgs in roles.items() if len(orgs) > 1}
    for line in log:
        if result.modes.get(line.request_id, ("",))[0] != "credits":
            continue
        for org, sign in ((line.requesting_org, -1), (rules.nodes[line.executing_node].owner, 1)):
            if participant_of(org, rules) in subs:
                subs[participant_of(org, rules)][org] += sign * line.credits
    return subs


def report(rules: Rules) -> str:
    with_peakpool, home_only = run(rules), run(rules, federation=False)
    log, first = with_peakpool["log"], with_peakpool["first"]
    out = ["SIMULATED: PeakPool core demo, fictitious roles and sites, simulated clock on a weekday"]
    for request, step in REQUESTS:
        out += ["", f"Step {step}. {TITLES[step]}"]
        out += show_request(request, first[request.id], log.get(request.id))
        if step == 4:
            b1, b2, alone = log["B1"].ts[11:19], log["B2"].ts[11:19], home_only["log"]["B2"].ts[11:19]
            out.append(f"  B1 started {b1}, B2 started {b2}: I1 left the home queue in step 3")
            out.append(f"  without the move in step 3 (all work at home), B2 would start at {alone}")
        out.append(f"  SIMULATED: {SIMULATED[step]}")

    result = with_peakpool["settlement"]
    out += ["", f"Step 5. {TITLES[5]}"]
    subs = sub_accounts(with_peakpool["log"].values(), result, rules)
    for participant, balance in sorted(result.balances.items()):
        line = f"  {participant}: {balance:+.4f} credits"
        if participant in subs:
            line += " (" + ", ".join(f"{org} {v:+.4f}" for org, v in sorted(subs[participant].items())) + ")"
        out.append(line)
    out.append(f"  sum of balances: {sum(result.balances.values()):.4f}")
    out.append(f"  money lines: {len(result.money_lines)}, internal lines: {len(result.internal_lines)}")
    out.append(f"  SIMULATED: {SIMULATED[5]}")

    out += ["", f"Step 6. {TITLES[6]} (at {clock(OCCUPANCY_AT)})"]
    out += ["  " + line for line in table(with_peakpool["occupancy"]).splitlines()]
    out.append(f"  SIMULATED: {SIMULATED[6]} External providers are not network nodes and are not shown.")
    return "\n".join(out)


def main() -> int:
    print(report(load_rules()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
