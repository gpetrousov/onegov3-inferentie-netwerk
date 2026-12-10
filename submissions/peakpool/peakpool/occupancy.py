"""Occupancy table: one view of every network node, as a grid operator shows congestion (#41). SIMULATED.

Each row is built from the same status the router uses (status_of), so what people see and what the router
decides cannot differ (governance.md, occupancy view). External providers are not network nodes and are left
out: we assume they always have capacity.

From the running gateways (python -m peakpool.gateway --all):

    python -m peakpool.occupancy
"""

import argparse
import dataclasses
from datetime import datetime, timedelta

from inferentienet.httpjson import request_json

from peakpool.plugins.capacity import NodeStatus, window_open
from peakpool.plugins.rules import Rules, opened_gpus
from peakpool.router.home_queue import HomeQueue, status_of

STATUS_FIELDS = [f.name for f in dataclasses.fields(NodeStatus) if f.name != "now"]


def node_row(node_id: str, queue: HomeQueue, rules: Rules, now: datetime) -> dict:
    """The published status of one node: the router's NodeStatus plus what the table shows."""
    node, nr = rules.nodes[node_id], rules.node_rules[node_id]
    status = status_of(queue, node, now)
    return {
        **{k: getattr(status, k) for k in STATUS_FIELDS},
        "owner": node.owner,
        "gpus": node.gpus,
        "capacity_opened_gpus": opened_gpus(node),
        "reserve_window_open": window_open(now, nr.reserve_hours, nr.reserve_weekends),
        "queue_length": len(queue.queued),
    }


def rows_from_state(state, rules: Rules) -> dict[str, dict]:
    """In one process (simulation, demo runner, tests): every network node in the routing state."""
    now = state.day + timedelta(seconds=state.clock_s)
    return {n: node_row(n, q, rules, now) for n, q in state.queues.items() if rules.nodes[n].owner}


def rows_from_gateways(urls: list[str]) -> dict[str, dict]:
    """Over HTTP: each gateway's GET /federation/v1/status. An unreachable gateway is left out."""
    rows = {}
    for url in urls:
        try:
            status, body, _ = request_json(f"{url}/federation/v1/status")
        except OSError:
            continue
        if status == 200:
            rows |= body["nodes"]
    return rows


def table(rows: dict[str, dict]) -> str:
    head = ["node", "owner", "GPUs", "in use", "free", "opened", "guest", "reserve window", "queue"]
    lines = []
    for node_id, r in sorted(rows.items()):
        in_use = r["gpus"] - r["free_gpus"]
        guest = r["guest_gpus_in_use"]
        lines.append(
            [
                node_id,
                r["owner"],
                str(r["gpus"]),
                f"{in_use} ({in_use / r['gpus']:.0%})",
                str(r["free_gpus"]),
                str(r["capacity_opened_gpus"]),
                f"{guest} ({guest / in_use:.0%} of use)" if in_use else "0",
                "open" if r["reserve_window_open"] else "closed",
                str(r["queue_length"]),
            ]
        )
    widths = [max(len(row[i]) for row in [head, *lines]) for i in range(len(head))]
    fmt = "  ".join(f"{{:<{w}}}" for w in widths)
    return "\n".join(
        ["SIMULATED occupancy per node", fmt.format(*head), *(fmt.format(*row) for row in lines)]
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base-port", type=int, default=8301, help="the gateways' first port, as in --all")
    parser.add_argument("--gateways", type=int, default=4)
    args = parser.parse_args(argv)
    urls = [f"http://127.0.0.1:{args.base_port + i}" for i in range(args.gateways)]
    print(table(rows_from_gateways(urls)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
