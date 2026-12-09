"""settle(log): run a decision log through settlement. Settlement reads the log; it never changes routing.

For each record: credits from the token table, the settlement mode, then the ledger (credits), a money
line (money), an internal line (same legal person) or an external line. Simulated data only.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path

from inferentienet.model import World, load_world

from peakpool.contract import LogRecord
from peakpool.plugins.rules import Rules, load_rules
from peakpool.settlement.credits import credits_for
from peakpool.settlement.ledger import Ledger
from peakpool.settlement.mode import settlement_mode
from peakpool.settlement.money import MoneyLine, money_line, monthly_statement, net_invoices
from peakpool.settlement.tariff import compute_tariffs


@dataclass
class SettlementResult:
    balances: dict[str, float]
    money_lines: list[MoneyLine] = field(default_factory=list)
    internal_lines: list[dict] = field(default_factory=list)
    external_lines: list[dict] = field(default_factory=list)
    modes: dict[str, tuple[str, str]] = field(default_factory=dict)  # request_id -> (mode, reason)
    statement: dict[str, dict[str, float]] = field(default_factory=dict)
    netting: list[dict] = field(default_factory=list)  # fallback mode only
    turnover: dict[str, float] = field(default_factory=dict)  # credit hours only (parameters.yaml)
    simulated: bool = True


def settle(
    records: list[LogRecord],
    rules: Rules | None = None,
    tariffs: dict | None = None,
    world: World | None = None,
) -> SettlementResult:
    rules = rules or load_rules()
    world = world or load_world()
    tariffs = compute_tariffs(rules, world=world) if tariffs is None else tariffs
    ledger = Ledger(rules, world)
    result = SettlementResult(balances=ledger.balances, turnover={p: 0.0 for p in rules.participants})
    deals = []
    for r in records:
        # fail closed: executed government work without a size class cannot be metered
        if r.decision in ("local", "federated") and not r.size_class:
            raise ValueError(f"{r.request_id}: {r.decision} without size_class, cannot count credits")
        # pause rule: the guest pays only for the executed share of the request
        credits = (
            credits_for(r.size_class, r.tokens_in, r.tokens_out) * r.executed_share if r.size_class else 0.0
        )
        mode, reason = settlement_mode(r, rules, ledger, credits)
        result.modes[r.request_id] = (mode, reason)
        if mode == "credits":
            ledger.apply(r.participant, r.executing_participant, credits)
            result.turnover[r.participant] += credits
            result.turnover[r.executing_participant] += credits
            deals.append((r.participant, r.executing_participant, credits))
        elif mode == "money":
            result.money_lines.append(
                money_line(r.request_id, r.participant, r.executing_participant, credits, tariffs)
            )
            deals.append((r.participant, r.executing_participant, credits))
        elif mode == "internal":
            node_owner = rules.nodes[r.executing_node].owner
            result.internal_lines.append(
                {
                    "request_id": r.request_id,
                    "participant": r.participant,
                    "from_sub_account": r.requesting_org,
                    "to_sub_account": node_owner,
                    "credits": credits,
                }
            )
        elif mode == "external":
            result.external_lines.append(
                {
                    "request_id": r.request_id,
                    "buyer": r.requesting_org,
                    "provider": r.executing_node,
                    "note": "provider's own price, no credits",
                }
            )
    result.statement = monthly_statement(deals, tariffs)
    if rules.params["switches"]["settlement_mode"] == "fallback":
        result.netting = net_invoices(result.money_lines)
    return result


def read_log(path: Path) -> list[LogRecord]:
    """One JSON object per line, with the LogRecord fields."""
    fields = set(LogRecord.__dataclass_fields__)
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [
        LogRecord(**{k: v for k, v in json.loads(line).items() if k in fields})
        for line in lines
        if line.strip()
    ]
