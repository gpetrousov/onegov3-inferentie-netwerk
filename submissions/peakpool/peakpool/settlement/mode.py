"""How one executed request is settled (governance.md, Settlement). Pure function, simulated data only.

own       the requesting organisation ran it on its own node: metering only
internal  another organisation of the same legal person: no balance change, sub-accounts only
credits   both participants on the credit track and the requester stays at or above its ondergrens
money     otherwise, the whole request, at the executor's cost tariff (also every deal in fallback mode)
external  an external provider: its own price, no credits
none      refused or still waiting: nothing to settle
"""

from peakpool.contract import LogRecord
from peakpool.plugins.rules import Rules
from peakpool.settlement.ledger import Ledger

EXECUTED = ("local", "federated", "external")
NOT_EXECUTED = ("wait", "refused")


def settlement_mode(record: LogRecord, rules: Rules, ledger: Ledger, credits: float) -> tuple[str, str]:
    if record.decision in NOT_EXECUTED:
        return "none", f"decision {record.decision}: nothing executed"
    if record.decision not in EXECUTED:  # fail closed: a typo must not make work free
        raise ValueError(
            f"{record.request_id}: unknown decision {record.decision!r}, expected one of "
            f"{EXECUTED + NOT_EXECUTED}"
        )
    if record.executing_node is None:
        raise ValueError(f"{record.request_id}: decision {record.decision} without executing_node")
    if record.decision == "external":
        return "external", "external provider: its own price under the requester's contract, no credits"
    node = rules.nodes[record.executing_node]
    if node.owner == record.requesting_org:
        return "own", "own work on own node: metering only"
    requester, executor = record.participant, record.executing_participant
    if requester == executor:
        return "internal", f"same legal person ({requester}): sub-accounts only, no balance change"
    if rules.params["switches"]["settlement_mode"] == "fallback":
        return "money", "fallback mode (lawyer question 1): money between separate legal persons"
    tracks = (rules.participants[requester].track, rules.participants[executor].track)
    if tracks != ("credit", "credit"):
        return "money", f"tracks {tracks[0]} / {tracks[1]}: at least one side on the money track"
    if not ledger.can_debit(requester, credits):
        return "money", f"{requester} would cross its ondergrens: the whole request in money"
    return "credits", "both on the credit track, requester stays above its ondergrens"
