"""Year-end rule (governance.md, Year-end rule). Pure function, simulated data only.

For each debtor: cap = plafond x annual turnover (hours given + hours received). Debt above the cap is
split over the creditors pro rata to their positive balances and paid in money at each creditor's tariff;
the creditors' balances go down by the same hours. Debt up to the cap carries over. A leaving participant
settles its whole balance. plafond 0 (lawyer question 6 fallback) means full zeroing.

TODO(review #64): governance.md (Leaving the network) settles a leaver's whole balance. Only a leaving
debtor is settled here; who pays out a leaving creditor is not in the docs yet.
"""

from peakpool.plugins.rules import Rules
from peakpool.settlement.money import tariff_of


def year_end(
    balances: dict[str, float],
    turnover: dict[str, float],
    rules: Rules,
    tariffs: dict,
    leaving: tuple[str, ...] = (),
) -> tuple[dict[str, float], list[dict]]:
    """Returns (balances after the rule, payments). Each payment: debtor, creditor, hours, tariff_eur, eur."""
    plafond = rules.params["plafond"]["share_of_annual_turnover"]
    new = dict(balances)
    creditors = {p: b for p, b in balances.items() if b > 1e-12}
    total_positive = sum(creditors.values())
    payments = []
    for debtor, balance in balances.items():
        if balance >= -1e-12:
            continue
        cap = 0.0 if debtor in leaving else plafond * turnover.get(debtor, 0.0)
        excess = -balance - cap
        if excess <= 1e-12:
            continue
        for creditor, positive in creditors.items():
            hours = excess * positive / total_positive
            tariff = tariff_of(creditor, tariffs)
            payments.append(
                {
                    "debtor": debtor,
                    "creditor": creditor,
                    "hours": hours,
                    "tariff_eur": tariff,
                    "eur": hours * tariff,
                }
            )
            new[debtor] += hours
            new[creditor] -= hours
    return new, payments
