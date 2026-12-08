"""Participant register helpers (rules/participants.yaml). Pure functions, simulated data only."""

from peakpool.plugins.rules import Rules


def participant_of(org_or_participant: str, rules: Rules) -> str:
    """The settlement party (legal person) of an organisation id, or the id itself if it is a participant."""
    if org_or_participant in rules.participants:
        return org_or_participant
    if org_or_participant in rules.org_participant:
        return rules.org_participant[org_or_participant]
    raise KeyError(f"{org_or_participant!r} is not an organisation or participant in rules/participants.yaml")


def same_legal_person(a: str, b: str, rules: Rules) -> bool:
    """True if a and b (organisation or participant ids) are one legal person: their work is internal."""
    return participant_of(a, rules) == participant_of(b, rules)


def track_of(org_or_participant: str, rules: Rules) -> str:
    """credit or money, for the year in the register."""
    return rules.participants[participant_of(org_or_participant, rules)].track


def has_own_nodes(org_or_participant: str, rules: Rules) -> bool:
    """False for a participant in start mode (no nodes of its own)."""
    subs = rules.participants[participant_of(org_or_participant, rules)].sub_accounts
    return any(node.owner in subs for node in rules.nodes.values())
