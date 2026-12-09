"""Load the rule files in rules/ plus the starter's data/ (unchanged) into one Rules object. Simulated."""

import math
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from inferentienet.model import World, load_world

from peakpool.contract import Node, Participant

RULES_DIR = Path(__file__).resolve().parents[2] / "rules"


@dataclass
class DataClassRule:
    own_node: bool
    other_organisation: bool
    external: bool
    processing_agreement: bool
    dedicated_slice: bool
    personal_data: bool


@dataclass
class NodeRules:
    """Our flags for one node, next to the starter's site data."""

    kind: str  # starter kind: overheid | onderzoek | commercieel
    accepts_data_classes: tuple[str, ...]
    accepts_tiers: tuple[str, ...]
    properties: frozenset[str]
    status: str
    security_level: str
    reserve_gpus: int
    reserve_hours: list[tuple[int, int]]
    reserve_weekends: bool
    dedicated_slice: bool
    processing_agreements: list[str]
    leased_to: str | None
    pauses_this_month: int
    # external providers only
    procurement_contracts: list[str] = field(default_factory=list)
    external_flags: dict[str, bool] = field(default_factory=dict)


@dataclass
class Rules:
    params: dict  # rules/parameters.yaml as read
    data_classes: dict[str, DataClassRule]
    urgency_rank: dict[str, int]
    size_models: dict[str, str]  # size class -> model id
    external_kinds: list[str]
    external_conditions: dict[str, dict]
    accepted_security_levels: list[str]
    participants: dict[str, Participant]
    org_participant: dict[str, str]  # organisation id -> participant id
    tariff_inputs: dict[str, dict]  # participant id -> yearly cost inputs (participants.yaml), {} if none
    nodes: dict[str, Node]
    node_rules: dict[str, NodeRules]
    model_class: dict[str, str]  # model id -> size class (starter catalogue)


def _read(rules_dir: Path, name: str) -> dict:
    return yaml.safe_load((rules_dir / name).read_text(encoding="utf-8"))


def load_rules(rules_dir: Path | None = None, world: World | None = None) -> Rules:
    rules_dir = Path(rules_dir) if rules_dir else RULES_DIR
    world = world or load_world()

    params = _read(rules_dir, "parameters.yaml")
    data_classes = {
        dc: DataClassRule(**row) for dc, row in _read(rules_dir, "data_classes.yaml")["classes"].items()
    }
    assert not data_classes["bijzonder"].other_organisation and not data_classes["bijzonder"].external, (
        "bijzonder never leaves its owner"
    )
    urgency = _read(rules_dir, "urgency.yaml")["classes"]
    size_models = {
        size: row["model"] for size, row in _read(rules_dir, "models.yaml")["size_classes"].items()
    }

    register = _read(rules_dir, "participants.yaml")
    participants, org_participant = {}, {}
    for pid, row in register["participants"].items():
        participants[pid] = Participant(pid, row["track"][register["year"]], row["sub_accounts"])
        for org in row["sub_accounts"]:
            org_participant[org] = pid

    external = _read(rules_dir, "external_providers.yaml")
    conditions = {cid: cond or {} for cid, cond in external["conditions"].items()}
    node_file = _read(rules_dir, "nodes.yaml")

    nodes, node_rules = {}, {}
    for sid, site in world.network.sites.items():
        row = {**node_file["defaults"], **(node_file["nodes"].get(sid) or {})}
        nr = NodeRules(
            kind=site.kind,
            accepts_data_classes=site.accepts_data_classes,
            accepts_tiers=site.accepts_tiers,
            properties=site.properties,
            status=row["status"],
            security_level=row["security_level"],
            reserve_gpus=row["reserve_gpus"],
            reserve_hours=[tuple(pair) for pair in row["reserve_windows"]["hours"]],
            reserve_weekends=row["reserve_windows"]["weekends"],
            dedicated_slice=row["dedicated_slice"],
            processing_agreements=row["processing_agreements"],
            leased_to=row["leased_to"],
            pauses_this_month=row["pauses_this_month"],
        )
        if site.kind in external["external_kinds"]:
            provider = external["providers"][sid]
            nr.procurement_contracts = provider["procurement_contracts"]
            nr.external_flags = {
                cid: provider[cid] for cid, cond in conditions.items() if not cond.get("starter_property")
            }
        node_rules[sid] = nr
        nodes[sid] = Node(
            id=sid,
            owner=site.owner,
            models=list(site.models),
            gpus=site.gpus,
            capacity_opened=site.max_external_share,
            reserve_windows=list(nr.reserve_hours),
            kind="overheid" if site.kind == "overheid" else "commercieel",
            flags=["dedicated_slice"] if nr.dedicated_slice else [],
            tariff_eur_per_gpu_hour=site.tariff_eur_per_gpu_hour,
        )

    return Rules(
        params=params,
        data_classes=data_classes,
        urgency_rank={u: row["rank"] for u, row in urgency.items()},
        size_models=size_models,
        external_kinds=external["external_kinds"],
        external_conditions=conditions,
        accepted_security_levels=node_file["accepted_security_levels"],
        participants=participants,
        org_participant=org_participant,
        tariff_inputs={pid: row.get("tariff_inputs") or {} for pid, row in register["participants"].items()},
        nodes=nodes,
        node_rules=node_rules,
        model_class={m.id: m.model_class for m in world.network.models.values()},
    )


def opened_gpus(node: Node) -> int:
    """Whole GPUs opened to the network: floor(gpus x capacity_opened)."""
    return math.floor(node.gpus * node.capacity_opened + 1e-9)
