"""Shared types between the rule checks and settlement (Tatiana) and routing (Yannis). Simulated data only.

A rule check:  check(request, node, rules, ...) -> ("allow" | "deny" | "wait", reason), in peakpool/plugins/.
               Live node state (free GPUs, guests in use, clock) is a NodeStatus in plugins/capacity.py.
The log:       one LogRecord per request, written as one JSON line; settle() reads it.
"""

from dataclasses import dataclass, field


@dataclass
class Participant:
    id: str  # settlement party (one legal person), e.g. staat
    track: str  # credit | money
    sub_accounts: list[str]  # organisation ids, e.g. ministerie, uitvoering


@dataclass
class Request:
    id: str
    requesting_org: str
    data_class: str | None  # None or unknown is refused by routing (fail closed)
    urgency: str  # kritiek | interactief | batch
    task_type: str
    tokens_in: int
    tokens_out: int
    arrival_s: float = 0.0  # queue order within an urgency class
    max_price_eur: float | None = None  # a filter on nodes, never a priority
    requests: int = 1  # a bundle of this many requests sharing the tokens, as in the starter's demand


@dataclass
class Node:
    id: str
    owner: str | None  # organisation id; None outside the federation
    models: list[str]
    gpus: int
    capacity_opened: float  # share lent to others, 0..1
    reserve_windows: list[tuple[int, int]] = field(default_factory=list)  # (start_hour, end_hour)
    kind: str = "overheid"  # overheid | commercieel
    flags: list[str] = field(default_factory=list)  # e.g. dedicated_slice (needed for vertrouwelijk)
    tariff_eur_per_gpu_hour: float = 0.0  # cost tariff, for the money track


@dataclass
class Decision:
    outcome: str  # local | federated | external | wait | refused
    reason: str
    node: str | None = None
    rejected: list[tuple[str, str]] = field(default_factory=list)  # (node, reason)


@dataclass
class LogRecord:
    """One line of the decision log, written once the request has run (or was refused).

    Metadata only, never prompts or outputs. Signatures of both gateways and the hash chain are
    described in governance.md, not built.
    """

    request_id: str
    ts: str
    requesting_org: str
    participant: str  # settlement party of the requester
    data_class: str | None
    urgency: str
    task_type: str
    decision: str  # a Decision.outcome
    routing_reason: str
    rejected_nodes: list[tuple[str, str]] = field(default_factory=list)
    executing_node: str | None = None
    executing_participant: str | None = None
    size_class: str | None = None  # klein | middel | groot | embedding
    model: str | None = None
    model_reason: str = ""
    tokens_in: int = 0
    tokens_out: int = 0
    executed_share: float = 1.0  # below 1 after a pause
    credits: float = 0.0
    energy_kwh: float = 0.0  # run time x the node's kWh per GPU-hour
    simulated: bool = True
