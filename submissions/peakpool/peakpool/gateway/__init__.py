"""One gateway per organisation over HTTP (#40). SIMULATED: no model runs, answers and figures are simulated.

Each gateway runs its organisation's node and simulates the external providers locally (assumed to always
have capacity). It reaches the other organisations' nodes only through their gateways:

  POST /v1/chat/completions             requesting side, for the organisation's own users. Headers
                                        X-Data-Class (required, fail closed), X-Urgency, X-Task. The
                                        gateway sets the requesting organisation itself, never the client.
                                        Asynchronous: 202 with the routing decision; 400 when refused.
  POST /federation/v1/chat/completions  receiving side, for other gateways: the node re-checks its own rules
                                        and answers the slot claim yes (202) or no (429).
  POST /federation/v1/done              the receiving gateway reports finished guest work; the requesting
                                        gateway then writes the log line.
  GET  /federation/v1/status            the node's status: free GPUs, capacity opened, reserve window, queue.
  GET  /v1/log                          this gateway's log lines.
  POST /v1/simulate/busy                demo only: {"gpus": n, "seconds": s} makes the own node busy.

Time is simulated: the clock starts at the current time of day and runs --speed times faster, so a job
holds its GPU for its simulated run time. Start all four gateways with:

    python -m peakpool.gateway --all

TODO(review #40): gateways call each other while holding their own lock; a request timeout ends any wait
between them. Good enough for the demo, not for real load.
Authentication between gateways (FSC) is described in governance.md, not built.
"""

import argparse
import dataclasses
import itertools
import threading
import time
from collections.abc import Callable
from datetime import datetime, timedelta
from http.server import ThreadingHTTPServer

from inferentienet.httpjson import JSONHandler, request_json

from peakpool import log
from peakpool.contract import Request
from peakpool.plugins import eligibility
from peakpool.plugins.capacity import NodeStatus, window_open
from peakpool.plugins.rules import Rules, load_rules, opened_gpus
from peakpool.router.choose_node import run_s
from peakpool.router.home_queue import Job, start, status_of
from peakpool.router.intake import size_class_for
from peakpool.router.route import move_clock, new_state, route, route_waiting

STATUS_FIELDS = [f.name for f in dataclasses.fields(NodeStatus) if f.name != "now"]


def tokens(body: dict) -> tuple[int, int]:
    """Estimated tokens, counted the same way by both gateways: about 4 characters per token."""
    messages = body.get("messages")
    if not isinstance(messages, list) or not messages:
        raise ValueError("'messages' must be a non-empty list")
    text = "".join(str(m.get("content", "")) for m in messages if isinstance(m, dict))
    return max(1, len(text) // 4), int(body.get("max_tokens") or 400)


def error(message: str) -> dict:
    return {"error": {"message": message}, "simulated": True}


class Peers:
    """The other organisations' nodes, reached through their gateways: the router's Remote."""

    def __init__(self, gateway: "Gateway", urls: dict[str, str]):
        self.gateway, self.urls = gateway, urls

    def statuses(self, now: datetime) -> dict[str, NodeStatus]:
        result = {}
        for org, url in self.urls.items():
            try:
                status, body, _ = request_json(f"{url}/federation/v1/status", timeout=self.gateway.timeout)
            except OSError:
                status, body = 503, {}
            for node in self.gateway.rules.nodes.values():
                if node.owner == org:  # a peer reports only on its own nodes; unreachable means no room
                    st = body.get("nodes", {}).get(node.id) if status == 200 else None
                    fields = {k: st[k] for k in STATUS_FIELDS} if st else {"free_gpus": 0}
                    result[node.id] = NodeStatus(now, **fields)
        return result

    def claim(self, job: Job, node_id: str) -> tuple[bool, str]:
        gw, request = self.gateway, job.request
        owner = gw.rules.nodes[node_id].owner
        try:
            status, body, _ = request_json(
                f"{self.urls[owner]}/federation/v1/chat/completions",
                payload=gw.bodies[request.id],
                headers={
                    "X-Origin-Org": gw.org,
                    "X-Data-Class": request.data_class,
                    "X-Urgency": request.urgency,
                    "X-Task": request.task_type,
                    "X-Target-Node": node_id,
                    "X-Request-Id": request.id,
                    "X-Callback": gw.url,
                },
                timeout=gw.timeout,
            )
        except OSError as exc:
            return False, f"slot claim rejected: gateway of {owner} unreachable ({exc})"
        if status != 202:
            return False, f"slot claim rejected by {owner}: {(body or {}).get('error', {}).get('message')}"
        job.started_s = gw.state.clock_s
        gw.pending[request.id] = (job, node_id)
        return True, body["reason"]


class Gateway:
    def __init__(
        self, org: str, rules: Rules, peers: dict[str, str], url: str, day: datetime, clock: Callable
    ):
        self.org, self.rules, self.url, self.day, self.clock = org, rules, url, day, clock
        self.node = next(n.id for n in rules.nodes.values() if n.owner == org)
        local = [self.node] + [n.id for n in rules.nodes.values() if n.owner is None]  # + external providers
        self.state = new_state(rules, day, local, Peers(self, peers))
        self.bodies: dict[str, dict] = {}  # request id -> body, to forward on a claim
        self.pending: dict[str, tuple[Job, str]] = {}  # crossed work, waiting for the done report
        self.callbacks: dict[str, str] = {}  # guest request id -> requesting gateway url
        self.counter = itertools.count(1)
        self.busy_counter = itertools.count(1)
        self.lock = threading.RLock()
        self.timeout = 3.0

    def now(self) -> datetime:
        return self.day + timedelta(seconds=self.state.clock_s)

    def tick(self) -> None:
        """Let time pass: finished guest work is reported to its gateway; queued work is routed again."""
        with self.lock:
            done_before = {n: len(q.done) for n, q in self.state.queues.items()}
            move_clock(self.state, self.rules, self.clock())
            finished = [job for n, q in self.state.queues.items() for job in q.done[done_before[n] :]]
            route_waiting(self.state, self.rules)
        for job in finished:
            if job.request.id in self.callbacks:
                url = self.callbacks.pop(job.request.id)
                try:
                    request_json(
                        f"{url}/federation/v1/done", {"request_id": job.request.id, "node": self.node}
                    )
                except OSError:
                    pass  # the requesting gateway is gone; nothing to log here

    # --- requesting side ------------------------------------------------------------------------------
    def chat(self, body: dict, headers) -> tuple[int, dict, dict]:
        tokens_in, tokens_out = tokens(body)
        with self.lock:
            request = Request(
                f"{self.org}-{next(self.counter)}",
                self.org,
                headers.get("X-Data-Class"),
                headers.get("X-Urgency") or "interactief",
                headers.get("X-Task") or "chat",
                tokens_in,
                tokens_out,
                arrival_s=max(self.clock(), self.state.clock_s),
            )
            self.bodies[request.id] = body
            decision = route(request, self.org, self.rules, self.state)
        routing = {"request_id": request.id, **dataclasses.asdict(decision), "simulated": True}
        if decision.outcome == "refused":
            return 400, {**error(decision.reason), "routing": routing}, {}
        return 202, {"status": "queued" if decision.outcome == "wait" else "accepted", "routing": routing}, {}

    def done(self, body: dict) -> tuple[int, dict, dict]:
        with self.lock:
            job, node_id = self.pending.pop(body.get("request_id"), (None, None))
            if job is None:
                return 404, error("unknown request id"), {}
            self.state.log.append(log.ran(job, node_id, self.rules, self.day))
        return 200, {"logged": job.request.id}, {}

    # --- receiving side -------------------------------------------------------------------------------
    def federation(self, body: dict, headers) -> tuple[int, dict, dict]:
        origin = headers.get("X-Origin-Org")
        if origin == self.org or not any(n.owner == origin for n in self.rules.nodes.values()):
            return 403, error("X-Origin-Org must be another member of the network"), {}
        if headers.get("X-Target-Node") != self.node:
            return 404, error(f"this gateway runs only {self.node}"), {}
        tokens_in, tokens_out = tokens(body)
        task = headers.get("X-Task") or "chat"
        size_class = size_class_for(task, tokens_in)
        if size_class is None:
            return 400, error(f"no model size for task {task!r}"), {}
        with self.lock:
            move_clock(self.state, self.rules, self.clock())
            request = Request(
                headers.get("X-Request-Id"),
                origin,
                headers.get("X-Data-Class"),
                headers.get("X-Urgency") or "interactief",
                task,
                tokens_in,
                tokens_out,
                arrival_s=self.state.clock_s,
            )
            node, queue = self.rules.nodes[self.node], self.state.queues[self.node]
            outcome, reason = eligibility.check(
                request, node, self.rules, size_class, status_of(queue, node, self.now())
            )
            if outcome != "allow":
                return 429, error(reason), {}
            job = Job(request, run_s(request, size_class, self.node, self.rules), size_class=size_class)
            start(queue, job, self.state.clock_s)  # the yes of the slot claim (router/slot_claim.py)
            self.callbacks[request.id] = headers.get("X-Callback")
        return 202, {"accepted": request.id, "node": self.node, "reason": reason, "simulated": True}, {}

    def status(self) -> dict:
        with self.lock:
            move_clock(self.state, self.rules, self.clock())
            node, queue = self.rules.nodes[self.node], self.state.queues[self.node]
            nr = self.rules.node_rules[self.node]
            st = status_of(queue, node, self.now())
            fields = {k: getattr(st, k) for k in STATUS_FIELDS}
            return {
                "org": self.org,
                "simulated": True,
                "nodes": {
                    self.node: {
                        **fields,
                        "gpus": node.gpus,
                        "capacity_opened_gpus": opened_gpus(node),
                        "reserve_window_open": window_open(self.now(), nr.reserve_hours, nr.reserve_weekends),
                        "queue_length": len(queue.queued),
                    }
                },
            }

    def busy(self, body: dict) -> dict:
        """Demo only: fill GPUs of the own node with the organisation's own work for some seconds."""
        with self.lock:
            move_clock(self.state, self.rules, self.clock())
            for _ in range(int(body.get("gpus", 1))):
                request = Request(
                    f"busy-{next(self.busy_counter)}", self.org, "intern", "batch", "chat", 0, 0
                )
                start(
                    self.state.queues[self.node],
                    Job(request, float(body.get("seconds", 3600))),
                    self.state.clock_s,
                )
        return self.status()

    def log_lines(self) -> dict:
        with self.lock:
            return {"log": [dataclasses.asdict(r) for r in self.state.log], "simulated": True}


class Handler(JSONHandler):
    def route(self, method, path, query, body, headers):
        gateway = self.server.gateway
        if method == "POST" and path == "/v1/chat/completions":
            return gateway.chat(body, headers)
        if method == "POST" and path == "/federation/v1/chat/completions":
            return gateway.federation(body, headers)
        if method == "POST" and path == "/federation/v1/done":
            return gateway.done(body)
        if method == "GET" and path == "/federation/v1/status":
            return 200, gateway.status(), {}
        if method == "GET" and path == "/v1/log":
            return 200, gateway.log_lines(), {}
        if method == "POST" and path == "/v1/simulate/busy":
            return 200, gateway.busy(body), {}
        return 404, error(f"no route for {method} {path}"), {}


def start_all(rules: Rules, base_port: int, day: datetime, clock: Callable) -> dict[str, Gateway]:
    """One gateway per organisation with a node, each on its own port, all in this process.

    base_port 0 lets the system pick free ports (tests).
    """
    orgs = sorted({n.owner for n in rules.nodes.values() if n.owner})
    servers = {
        org: ThreadingHTTPServer(("127.0.0.1", base_port and base_port + i), Handler)
        for i, org in enumerate(orgs)
    }
    urls = {org: f"http://127.0.0.1:{s.server_address[1]}" for org, s in servers.items()}
    gateways = {}
    for org, server in servers.items():
        peers = {o: u for o, u in urls.items() if o != org}
        gateways[org] = server.gateway = Gateway(org, rules, peers, urls[org], day, clock)
        threading.Thread(target=server.serve_forever, daemon=True).start()
    return gateways


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--all", action="store_true", required=True, help="start every organisation's gateway"
    )
    parser.add_argument("--base-port", type=int, default=8301)
    parser.add_argument("--speed", type=float, default=60.0, help="simulated seconds per real second")
    args = parser.parse_args(argv)
    now = datetime.now()
    day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    start_s, t0 = (now - day).total_seconds(), time.monotonic()
    gateways = start_all(
        load_rules(), args.base_port, day, lambda: start_s + (time.monotonic() - t0) * args.speed
    )
    for org, gw in gateways.items():
        print(f"SIMULATED gateway of {org} ({gw.node}): {gw.url}", flush=True)
    while True:
        time.sleep(1)
        for gw in gateways.values():
            gw.tick()
