"""Credit ledger with the ondergrens (negative balance limit). Simulated data only.

Executor +credits, requester -credits, so the balances always sum to 0. The ondergrens is
share_of_capacity_opened x the capacity a participant opened to the network in a quarter.

TODO(review #61): governance.md recalculates the ondergrens every quarter; the prototype computes it once,
when the Ledger is made, because the simulation covers one day and opened capacity is fixed in the data.
"""

from inferentienet.model import World, load_world

from peakpool.plugins.rules import Rules
from peakpool.settlement.capacity import opened_hours_per_quarter


class Ledger:
    def __init__(self, rules: Rules, world: World | None = None, limits: dict[str, float] | None = None):
        world = world or load_world()
        self.balances = {pid: 0.0 for pid in rules.participants}
        share = rules.params["ondergrens"]["share_of_capacity_opened"]
        if limits is None:
            limits = {pid: share * opened_hours_per_quarter(pid, rules, world) for pid in rules.participants}
        self.limits = limits

    def can_debit(self, participant: str, credits: float) -> bool:
        """True if the participant stays at or above its ondergrens after paying these credits."""
        return self.balances[participant] - credits >= -self.limits[participant] - 1e-12

    def apply(self, requester: str, executor: str, credits: float) -> None:
        if requester == executor:
            raise ValueError("work inside one legal person is internal, not a credit deal")
        if not self.can_debit(requester, credits):
            raise ValueError(f"{requester} would cross its ondergrens; settle this request in money")
        self.balances[requester] -= credits
        self.balances[executor] += credits

    def total(self) -> float:
        return sum(self.balances.values())
