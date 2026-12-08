"""The shared contract between the rule checks and settlement (Tatiana) and the routing side (Yannis).

The code is the contract: change a name or field here only through a small PR that both of us approve.
Everything runs on simulated data and fictitious organisations.

Two interfaces:
    Check:        check(request, node, params) -> CheckResult(outcome, reason)
    RoutingStep:  step(request, state) -> Decision, or None to pass the request on to the next step

And one record that crosses from routing to settlement: LogRecord, one JSON line per request.

Check outcomes, for one request on one node:
    allow  this node may run it now
    wait   not now, but possibly later (home full, reserve window closed, kritiek stays home and waits)
    deny   never on this node (wrong data class, missing model, too low security level)
Combined per node with deny > wait > allow; see combine().
"""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import asdict, dataclass, field
from typing import Any, Literal

DataClass = Literal["openbaar", "intern", "vertrouwelijk", "bijzonder"]
Urgency = Literal["kritiek", "interactief", "batch"]
SizeClass = Literal["klein", "middel", "groot", "embedding"]  # the starter's model classes
Track = Literal["credit", "money"]
NodeKind = Literal["overheid", "onderzoek", "commercieel"]  # the starter's site kinds

Outcome = Literal["allow", "deny", "wait"]
OUTCOMES: tuple[Outcome, ...] = ("allow", "deny", "wait")

# local: runs at the requester's own node; federated: at another participant's node;
# external: at a commercial EU provider (openbaar/intern only); wait: queued, never dropped;
# refused: fail closed (missing or unknown data class, or no node can ever take it).
DecisionOutcome = Literal["local", "federated", "external", "wait", "refused"]
DECISION_OUTCOMES: tuple[DecisionOutcome, ...] = ("local", "federated", "external", "wait", "refused")
RUNS_SOMEWHERE: frozenset[str] = frozenset({"local", "federated", "external"})

Params = Mapping[str, Any]  # rule parameters from rules/parameters.yaml (minimum gain, ondergrens, ...)


@dataclass(frozen=True)
class Request:
    """What a requesting gateway knows about one request. Metadata only: never the prompt or the output.

    Fields stay plain strings on purpose: an unknown or missing data class must reach the first routing
    step, which refuses it with a reason (fail closed), instead of crashing in the constructor.
    """

    id: str
    requesting_org: str  # set by the org's own gateway, never by the client
    data_class: str | None
    urgency: str
    task_type: str
    tokens_in: int  # estimated before routing, actual in the log
    tokens_out: int
    requested_model: str | None = None  # a larger model than the task table gives
    max_price_eur: float | None = None  # money track only: routing filter, never priority
    arrival_s: float = 0.0  # queue order within an urgency class


@dataclass(frozen=True)
class Participant:
    """A settlement party: one legal person. Its organisations are sub-accounts (management info only)."""

    id: str
    legal_person: str
    track: Track
    sub_accounts: tuple[str, ...]  # organisation ids, as in the starter's network.yaml
    has_nodes: bool


@dataclass(frozen=True)
class ReserveWindow:
    """Hours in which an owner lends its kritiek reserve, for batch work only. May wrap midnight (22 -> 6)."""

    start_hour: int
    end_hour: int

    def contains(self, hour: float) -> bool:
        h = hour % 24
        if self.start_hour <= self.end_hour:
            return self.start_hour <= h < self.end_hour
        return h >= self.start_hour or h < self.end_hour


@dataclass
class Node:
    """A GPU pool. Static fields describe it; the live fields at the bottom are its published status."""

    id: str
    owner: str | None  # organisation id; None for a node outside the federation
    kind: NodeKind
    gpus: int
    models: tuple[str, ...]
    security_level: str | None  # e.g. "BIO2"; None when unknown (external)
    capacity_opened: float  # share of the GPUs opened to other participants, 0..1
    reserve_share: float = 0.0  # share kept for the owner's own kritiek work
    reserve_windows: tuple[ReserveWindow, ...] = ()
    flags: frozenset[str] = frozenset()  # e.g. dedicated_slice, eu_jurisdiction, zdr, no_training
    tariff_eur_per_gpu_hour: float | None = None  # cost tariff, for the money track
    # Live status, published for slot booking and the occupancy table. Pause statistics come later.
    utilisation: float = 0.0  # 0..1 of all GPUs
    guest_utilisation: float = 0.0  # 0..1 of all GPUs, taken by other participants' work
    queue_length: int = 0


@dataclass(frozen=True)
class CheckResult:
    """The result of one rule check. Unpacks as a tuple: `outcome, reason = check(...)`."""

    outcome: Outcome
    reason: str
    check: str = ""  # name of the check, for the rejected-nodes list and the log

    def __post_init__(self) -> None:
        if self.outcome not in OUTCOMES:
            raise ValueError(f"outcome must be one of {OUTCOMES}, not {self.outcome!r}")
        if not self.reason:
            raise ValueError("every check result needs a human-readable reason")

    def __iter__(self) -> Iterator[str]:
        return iter((self.outcome, self.reason))


def combine(results: Sequence[CheckResult]) -> CheckResult:
    """All checks for one request on one node: the first deny wins, then the first wait, else allow.

    No results means no check ran, which fails closed.
    """
    if not results:
        return CheckResult("deny", "no checks ran (fail closed)", "combine")
    for outcome in ("deny", "wait"):
        for result in results:
            if result.outcome == outcome:
                return result
    return CheckResult("allow", "; ".join(r.reason for r in results), "combine")


@dataclass(frozen=True)
class Rejection:
    """A node the router looked at and did not use, and why."""

    node: str
    outcome: Literal["deny", "wait"]
    reason: str


@dataclass(frozen=True)
class Decision:
    """The outcome of routing one request."""

    outcome: DecisionOutcome
    reason: str
    node: str | None = None  # where it runs; None for wait and refused
    model: str | None = None
    rejected: tuple[Rejection, ...] = ()

    def __post_init__(self) -> None:
        if self.outcome not in DECISION_OUTCOMES:
            raise ValueError(f"outcome must be one of {DECISION_OUTCOMES}, not {self.outcome!r}")
        if (self.node is not None) != (self.outcome in RUNS_SOMEWHERE):
            raise ValueError(f"a {self.outcome!r} decision {'needs' if self.node is None else 'has no'} node")
        if not self.reason:
            raise ValueError("every decision needs a human-readable reason")


@dataclass
class RoutingState:
    """What a routing step may read: the participants, the nodes with their live status, the parameters."""

    participants: dict[str, Participant]
    nodes: dict[str, Node]
    params: Params = field(default_factory=dict)
    now_s: float = 0.0  # simulated seconds since 00:00

    def participant_of(self, org: str) -> Participant:
        for participant in self.participants.values():
            if org in participant.sub_accounts:
                return participant
        raise KeyError(f"organisation {org!r} belongs to no participant")

    def hour(self) -> float:
        return (self.now_s / 3600) % 24


Check = Callable[[Request, Node, Params], CheckResult]
RoutingStep = Callable[[Request, RoutingState], Decision | None]


@dataclass(frozen=True)
class LogRecord:
    """One line of the decision log, which settle() reads. Metadata only: never prompts or outputs.

    Settlement mode and euro amounts are not in the line; settle() derives them.
    """

    request_id: str
    ts: str  # ISO 8601
    requesting_org: str
    participant: str
    data_class: str | None
    urgency: str
    task_type: str
    decision: DecisionOutcome
    routing_reason: str
    executing_node: str | None = None
    executing_participant: str | None = None  # None for external work and for wait/refused
    size_class: SizeClass | None = None
    model: str | None = None
    model_reason: str = ""
    rejected_nodes: tuple[Rejection, ...] = ()
    tokens_in: int = 0  # actual counts
    tokens_out: int = 0
    executed_share: float = 1.0  # below 1 after a pause
    credits: float | None = None  # from settlement.credits_for
    simulated: bool = True

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False, separators=(",", ":"))

    @classmethod
    def from_json(cls, line: str) -> LogRecord:
        data = json.loads(line)
        data["rejected_nodes"] = tuple(Rejection(**r) for r in data.get("rejected_nodes", ()))
        return cls(**data)
