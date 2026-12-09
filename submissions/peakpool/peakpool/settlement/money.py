"""Money lines and the monthly euro statement. Simulated data only, no money moves."""

from dataclasses import dataclass


@dataclass
class MoneyLine:
    request_id: str
    payer: str
    payee: str
    credits: float
    tariff_eur: float
    eur: float


def money_line(request_id: str, payer: str, payee: str, credits: float, tariffs: dict) -> MoneyLine:
    """credits x the executor's cost tariff in EUR per normalised GPU-hour."""
    tariff = tariff_of(payee, tariffs)
    return MoneyLine(request_id, payer, payee, credits, tariff, credits * tariff)


def tariff_of(participant: str, tariffs: dict) -> float:
    """The executor's tariff; a missing one stops the run, it is never priced at 0."""
    tariff = tariffs.get(participant)
    if tariff is None:
        raise ValueError(
            f"no cost tariff for {participant}: enter its tariff_inputs in rules/participants.yaml"
        )
    return tariff


def monthly_statement(deals: list[tuple[str, str, float]], tariffs: dict) -> dict[str, dict[str, float]]:
    """Per participant, from every deal between separate legal persons (credits and money alike):
    hours received = cost, hours given = income, both valued at the executor's tariff.
    deals: (requester, executor, credits)."""
    out: dict[str, dict[str, float]] = {}
    for requester, executor, credits in deals:
        eur = credits * tariff_of(executor, tariffs)
        r = out.setdefault(
            requester, {"received_hours": 0.0, "cost_eur": 0.0, "given_hours": 0.0, "income_eur": 0.0}
        )
        e = out.setdefault(
            executor, {"received_hours": 0.0, "cost_eur": 0.0, "given_hours": 0.0, "income_eur": 0.0}
        )
        r["received_hours"] += credits
        r["cost_eur"] += eur
        e["given_hours"] += credits
        e["income_eur"] += eur
    return out


def print_statement(statement: dict[str, dict[str, float]], month: str) -> str:
    lines = [
        f"SIMULATED: monthly euro statement {month} (no money moves for credit deals)",
        f"{'participant':12} {'received h':>11} {'cost EUR':>10} {'given h':>9} {'income EUR':>11}",
    ]
    for pid, s in sorted(statement.items()):
        lines.append(
            f"{pid:12} {s['received_hours']:11.3f} {s['cost_eur']:10.2f} "
            f"{s['given_hours']:9.3f} {s['income_eur']:11.2f}"
        )
    return "\n".join(lines)


def net_invoices(lines: list[MoneyLine]) -> list[dict]:
    """Fallback mode: both sides invoice gross, only the difference is paid (verrekening), per pair."""
    pairs: dict[tuple[str, str], float] = {}
    for line in lines:
        a, b = sorted((line.payer, line.payee))
        sign = 1 if line.payer == a else -1  # positive = a owes b
        pairs[(a, b)] = pairs.get((a, b), 0.0) + sign * line.eur
    gross = {}
    for line in lines:
        gross[(line.payer, line.payee)] = gross.get((line.payer, line.payee), 0.0) + line.eur
    out = []
    for (a, b), net in sorted(pairs.items()):
        payer, payee = (a, b) if net >= 0 else (b, a)
        out.append(
            {
                "between": (a, b),
                "gross_a_to_b": gross.get((a, b), 0.0),
                "gross_b_to_a": gross.get((b, a), 0.0),
                "payer": payer,
                "payee": payee,
                "net_eur": abs(net),
            }
        )
    return out
