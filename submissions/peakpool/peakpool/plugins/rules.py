"""Load and validate the rule files in rules/. Simulated data only.

load_rules() reads every file in rules/ plus the starter's data/ (unchanged) and returns one Rules object.
It fails loudly: a missing file, a missing key, a wrong type or a value out of range raises RulesError
with the file and key, so a typo in a rule file never turns into a silent default.
"""

import math
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from inferentienet.model import World, load_world

from peakpool.contract import LogRecord, Node, Participant

RULES_DIR = Path(__file__).resolve().parents[2] / "rules"

DATA_CLASSES = ("openbaar", "intern", "vertrouwelijk", "bijzonder")
URGENCIES = ("kritiek", "interactief", "batch")
TRACKS = ("credit", "money")
NODE_STATUSES = ("active", "paused", "offline")


class RulesError(ValueError):
    """A rule file is missing, incomplete or has a value out of range."""


@dataclass
class Parameters:
    ondergrens_share: float
    plafond_share: float
    min_gain_s: dict[str, float]
    kritiek_missing_model_max_host_share: float
    kritiek_quota: float | None
    pause_move_offer_after_min: float
    pause_review_per_month: int
    utilisation_norm: float
    depreciation_years: tuple[int, int]
    tariff_components: list[str]
    token_table_max_change: float
    node_deviation_review: float
    emergency_max_hours: float
    log_fields: list[str]
    log_retention: str
    settlement_mode: str
    settlement_frequency: str
    use_actual_utilisation: bool
    leased_nodes_allowed: bool
    high_risk_log_filter_enabled: bool
    emergency_mode_enabled: bool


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
    keeps_deployer_logs: bool
    pauses_this_month: int
    # external providers only
    procurement_contracts: list[str] = field(default_factory=list)
    external_flags: dict[str, bool] = field(default_factory=dict)


@dataclass
class Rules:
    params: Parameters
    data_classes: dict[str, DataClassRule]
    urgency_rank: dict[str, int]
    price_multiplier: dict[str, float]
    size_models: dict[str, str]  # size class -> model id
    task_models: tuple  # the starter's task_models rules, in order
    external_kinds: tuple[str, ...]
    external_conditions: dict[str, dict]
    accepted_security_levels: tuple[str, ...]
    participants: dict[str, Participant]
    org_participant: dict[str, str]  # organisation (role) id -> participant id
    nodes: dict[str, Node]
    node_rules: dict[str, NodeRules]
    model_class: dict[str, str]  # model id -> size class (starter catalogue)
    year: int


# ---------------------------------------------------------------- small strict readers


def _get(d, key, where):
    if not isinstance(d, dict) or key not in d:
        raise RulesError(f"{where}: missing key {key!r}")
    return d[key]


def _num(d, key, where, lo=None, hi=None, allow_none=False):
    v = _get(d, key, where)
    if v is None and allow_none:
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise RulesError(f"{where}.{key}: expected a number, got {v!r}")
    if (lo is not None and v < lo) or (hi is not None and v > hi):
        raise RulesError(f"{where}.{key}: {v} is outside [{lo}, {hi}]")
    return v


def _bool(d, key, where):
    v = _get(d, key, where)
    if not isinstance(v, bool):
        raise RulesError(f"{where}.{key}: expected true or false, got {v!r}")
    return v


def _choice(d, key, where, choices):
    v = _get(d, key, where)
    if v not in choices:
        raise RulesError(f"{where}.{key}: {v!r} is not one of {list(choices)}")
    return v


def _list(d, key, where):
    v = _get(d, key, where)
    if not isinstance(v, list):
        raise RulesError(f"{where}.{key}: expected a list, got {v!r}")
    return v


def _read(rules_dir: Path, name: str) -> dict:
    path = rules_dir / name
    if not path.exists():
        raise RulesError(f"rules file {name} is missing in {rules_dir}")
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise RulesError(f"{name}: expected a mapping at the top")
    if raw.get("simulated") is not True:
        raise RulesError(f"{name}: must start with 'simulated: true' (this prototype is simulated)")
    return raw


# ---------------------------------------------------------------- one reader per file


def _parameters(raw: dict) -> Parameters:
    w = "parameters.yaml"
    min_gain = _get(raw, "min_gain_s", w)
    kritiek = _get(raw, "kritiek", w)
    pause = _get(raw, "pause", w)
    tariff = _get(raw, "tariff", w)
    tokens = _get(raw, "token_table", w)
    log = _get(raw, "log", w)
    sw = _get(raw, "switches", w)
    years = _list(tariff, "depreciation_years", f"{w}.tariff")
    if len(years) != 2 or not all(isinstance(y, int) for y in years) or years[0] > years[1]:
        raise RulesError(f"{w}.tariff.depreciation_years: expected [min, max] in whole years, got {years!r}")
    fields = _list(log, "fields", f"{w}.log")
    unknown = set(fields) - set(LogRecord.__dataclass_fields__) - {"simulated"}
    known_extra = {"executing_node", "size_class", "queue_wait_s"}
    if unknown - known_extra:
        raise RulesError(f"{w}.log.fields: unknown log fields {sorted(unknown - known_extra)}")
    for need in ("simulated", "request_id", "data_class", "decision", "routing_reason"):
        if need not in fields:
            raise RulesError(f"{w}.log.fields: {need!r} is required")
    return Parameters(
        ondergrens_share=_num(
            _get(raw, "ondergrens", w), "share_of_capacity_opened", f"{w}.ondergrens", 0, 1
        ),
        plafond_share=_num(_get(raw, "plafond", w), "share_of_annual_turnover", f"{w}.plafond", 0, 1),
        min_gain_s={u: _num(min_gain, u, f"{w}.min_gain_s", 0) for u in ("interactief", "batch")},
        kritiek_missing_model_max_host_share=_num(
            kritiek, "missing_model_max_host_share", f"{w}.kritiek", 0, 1
        ),
        kritiek_quota=_num(kritiek, "quota_per_participant", f"{w}.kritiek", 0, allow_none=True),
        pause_move_offer_after_min=_num(pause, "move_offer_after_min", f"{w}.pause", 0),
        pause_review_per_month=_num(pause, "council_review_after_pauses_per_month", f"{w}.pause", 0),
        utilisation_norm=_num(tariff, "utilisation_norm", f"{w}.tariff", 0.01, 1),
        depreciation_years=(years[0], years[1]),
        tariff_components=_list(tariff, "components", f"{w}.tariff"),
        token_table_max_change=_num(tokens, "max_change_per_quarter", f"{w}.token_table", 0, 1),
        node_deviation_review=_num(tokens, "node_deviation_review", f"{w}.token_table", 0, 1),
        emergency_max_hours=_num(_get(raw, "emergency_mode", w), "max_hours", f"{w}.emergency_mode", 0),
        log_fields=fields,
        log_retention=str(_get(log, "retention", f"{w}.log")),
        settlement_mode=_choice(sw, "settlement_mode", f"{w}.switches", ("credits", "fallback")),
        settlement_frequency=_choice(sw, "settlement_frequency", f"{w}.switches", ("yearly", "quarterly")),
        use_actual_utilisation=_bool(sw, "use_actual_utilisation", f"{w}.switches"),
        leased_nodes_allowed=_bool(sw, "leased_nodes_allowed", f"{w}.switches"),
        high_risk_log_filter_enabled=_bool(sw, "high_risk_log_filter_enabled", f"{w}.switches"),
        emergency_mode_enabled=_bool(sw, "emergency_mode_enabled", f"{w}.switches"),
    )


def _data_classes(raw: dict) -> dict[str, DataClassRule]:
    w = "data_classes.yaml"
    classes = _get(raw, "classes", w)
    if set(classes) != set(DATA_CLASSES):
        raise RulesError(f"{w}.classes: expected exactly {list(DATA_CLASSES)}, got {list(classes)}")
    out = {}
    for dc, row in classes.items():
        keys = DataClassRule.__dataclass_fields__
        out[dc] = DataClassRule(**{k: _bool(row, k, f"{w}.{dc}") for k in keys})
    if out["bijzonder"].other_organisation or out["bijzonder"].external:
        raise RulesError(f"{w}.bijzonder: bijzonder never leaves its owner (hard invariant)")
    return out


def _urgency(raw: dict) -> tuple[dict[str, int], dict[str, float]]:
    w = "urgency.yaml"
    classes = _get(raw, "classes", w)
    if set(classes) != set(URGENCIES):
        raise RulesError(f"{w}.classes: expected exactly {list(URGENCIES)}, got {list(classes)}")
    rank = {u: _num(row, "rank", f"{w}.{u}", 1) for u, row in classes.items()}
    if len(set(rank.values())) != len(rank):
        raise RulesError(f"{w}: two urgency classes have the same rank")
    mult = {u: _num(row, "price_multiplier", f"{w}.{u}", 0) for u, row in classes.items()}
    return rank, mult


def _size_models(raw: dict, world: World) -> dict[str, str]:
    w = "models.yaml"
    sizes = _get(raw, "size_classes", w)
    out = {}
    for size, row in sizes.items():
        model = _get(row, "model", f"{w}.{size}")
        if model not in world.network.models:
            raise RulesError(f"{w}.{size}.model: {model!r} is not in the starter's model catalogue")
        if world.network.models[model].model_class != size:
            raise RulesError(f"{w}.{size}.model: {model!r} is not a {size} model in the starter catalogue")
        out[size] = model
    for rule in world.policy.task_models:
        if rule.model_class not in out:
            raise RulesError(f"{w}: starter task {rule.task!r} needs size class {rule.model_class!r}")
    return out


def _participants(raw: dict, world: World) -> tuple[dict[str, Participant], dict[str, str], int]:
    w = "participants.yaml"
    year = _num(raw, "year", w, 2000)
    parts, org_of = {}, {}
    for pid, row in _get(raw, "participants", w).items():
        where = f"{w}.{pid}"
        subs = _list(row, "sub_accounts", where)
        for org in subs:
            if org not in world.network.organisations:
                raise RulesError(f"{where}.sub_accounts: {org!r} is not a starter organisation")
            if org in org_of:
                raise RulesError(f"{where}.sub_accounts: {org!r} already belongs to {org_of[org]!r}")
            org_of[org] = pid
        tracks = _get(row, "track", where)
        if year not in tracks:
            raise RulesError(f"{where}.track: no track for year {year}")
        track = _choice(tracks, year, f"{where}.track", TRACKS)
        has_nodes = any(s.owner in subs for s in world.network.sites.values())
        if track == "credit" and not has_nodes:
            raise RulesError(f"{where}: without own nodes (start mode) only the money track is allowed")
        inputs = _get(row, "tariff_inputs", where)
        for key, val in (inputs or {}).items():
            if val is not None and (isinstance(val, bool) or not isinstance(val, (int, float)) or val < 0):
                raise RulesError(f"{where}.tariff_inputs.{key}: expected a number >= 0 or null, got {val!r}")
        parts[pid] = Participant(pid, track, list(subs))
    missing = set(world.network.organisations) - set(org_of)
    if missing:
        raise RulesError(f"{w}: organisations without a participant: {sorted(missing)}")
    return parts, org_of, year


def _windows(value, where) -> list[tuple[int, int]]:
    out = []
    for pair in value:
        ok = isinstance(pair, list) and len(pair) == 2
        if not (ok and all(isinstance(h, int) and 0 <= h <= 24 for h in pair)):
            raise RulesError(f"{where}: expected [start_hour, end_hour], got {pair!r}")
        out.append((pair[0], pair[1]))
    return out


def _nodes(raw: dict, ext_raw: dict, conditions: dict, world: World, params: Parameters):
    w = "nodes.yaml"
    defaults = _get(raw, "defaults", w)
    levels = tuple(_list(raw, "accepted_security_levels", w))
    listed = _get(raw, "nodes", w)
    providers = _get(ext_raw, "providers", "external_providers.yaml")
    external_kinds = tuple(_list(ext_raw, "external_kinds", "external_providers.yaml"))
    nodes, node_rules = {}, {}
    for sid, site in world.network.sites.items():
        if sid not in listed:
            raise RulesError(f"{w}.nodes: starter site {sid!r} is missing")
        row = {**defaults, **(listed[sid] or {})}
        where = f"{w}.{sid}"
        windows = _get(row, "reserve_windows", where)
        agreements = _list(row, "processing_agreements", where)
        for org in agreements:
            if org not in world.network.organisations:
                raise RulesError(f"{where}.processing_agreements: {org!r} is not a starter organisation")
        leased_to = _get(row, "leased_to", where)
        if leased_to is not None and not params.leased_nodes_allowed:
            raise RulesError(f"{where}.leased_to: set, but switches.leased_nodes_allowed is false (Q8)")
        nr = NodeRules(
            kind=site.kind,
            accepts_data_classes=site.accepts_data_classes,
            accepts_tiers=site.accepts_tiers,
            properties=site.properties,
            status=_choice(row, "status", where, NODE_STATUSES),
            security_level=str(_get(row, "security_level", where)),
            reserve_gpus=int(_num(row, "reserve_gpus", where, 0, site.gpus)),
            reserve_hours=_windows(_list(windows, "hours", f"{where}.reserve_windows"), where),
            reserve_weekends=_bool(windows, "weekends", f"{where}.reserve_windows"),
            dedicated_slice=_bool(row, "dedicated_slice", where),
            processing_agreements=list(agreements),
            leased_to=leased_to,
            keeps_deployer_logs=_bool(row, "keeps_deployer_logs", where),
            pauses_this_month=int(_num(row, "pauses_this_month", where, 0)),
        )
        if site.kind in external_kinds:
            prov = _get(providers, sid, "external_providers.yaml.providers")
            pw = f"external_providers.yaml.providers.{sid}"
            nr.procurement_contracts = list(_list(prov, "procurement_contracts", pw))
            nr.external_flags = {
                cid: _bool(prov, cid, pw)
                for cid, cond in conditions.items()
                if not cond.get("starter_property")
            }
        flags = ["dedicated_slice"] if nr.dedicated_slice else []
        nodes[sid] = Node(
            id=sid,
            owner=site.owner,
            models=list(site.models),
            gpus=site.gpus,
            capacity_opened=site.max_external_share,
            reserve_windows=list(nr.reserve_hours),
            kind="overheid" if site.kind == "overheid" else "commercieel",
            flags=flags,
            tariff_eur_per_gpu_hour=site.tariff_eur_per_gpu_hour,
        )
        node_rules[sid] = nr
    extra = set(listed) - set(world.network.sites)
    if extra:
        raise RulesError(f"{w}.nodes: unknown sites {sorted(extra)} (not in the starter's data/network.yaml)")
    return nodes, node_rules, levels, external_kinds


def load_rules(rules_dir: Path | None = None, world: World | None = None) -> Rules:
    """Read and check every rule file. Raises RulesError on the first problem."""
    rules_dir = Path(rules_dir) if rules_dir else RULES_DIR
    world = world or load_world()
    params = _parameters(_read(rules_dir, "parameters.yaml"))
    data_classes = _data_classes(_read(rules_dir, "data_classes.yaml"))
    rank, mult = _urgency(_read(rules_dir, "urgency.yaml"))
    size_models = _size_models(_read(rules_dir, "models.yaml"), world)
    participants, org_of, year = _participants(_read(rules_dir, "participants.yaml"), world)
    ext_raw = _read(rules_dir, "external_providers.yaml")
    conditions = {k: (v or {}) for k, v in _get(ext_raw, "conditions", "external_providers.yaml").items()}
    for cid, cond in conditions.items():
        prop = cond.get("starter_property")
        if prop is not None and not isinstance(prop, str):
            raise RulesError(f"external_providers.yaml.conditions.{cid}.starter_property: expected a name")
    nodes, node_rules, levels, ext_kinds = _nodes(
        _read(rules_dir, "nodes.yaml"), ext_raw, conditions, world, params
    )
    return Rules(
        params=params,
        data_classes=data_classes,
        urgency_rank=rank,
        price_multiplier=mult,
        size_models=size_models,
        task_models=world.policy.task_models,
        external_kinds=ext_kinds,
        external_conditions=conditions,
        accepted_security_levels=levels,
        participants=participants,
        org_participant=org_of,
        nodes=nodes,
        node_rules=node_rules,
        model_class={m.id: m.model_class for m in world.network.models.values()},
        year=year,
    )


def opened_gpus(node: Node) -> int:
    """Whole GPUs opened to the network: floor(gpus x capacity_opened)."""
    return math.floor(node.gpus * node.capacity_opened + 1e-9)
