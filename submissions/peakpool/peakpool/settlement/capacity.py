"""Normalised GPU-hours per participant, from the starter's network (gpus x speed_factor). Simulated."""

from inferentienet.model import World, load_world

from peakpool.plugins.rules import Rules, opened_gpus

HOURS_PER_YEAR = 8760
HOURS_PER_QUARTER = HOURS_PER_YEAR / 4


def _sites(participant: str, rules: Rules, world: World):
    subs = rules.participants[participant].sub_accounts
    return [(rules.nodes[s.id], s) for s in world.network.sites.values() if s.owner in subs]


def available_hours_per_year(participant: str, rules: Rules, world: World | None = None) -> float:
    """All GPUs of the participant's nodes, in normalised (reference) GPU-hours per year."""
    world = world or load_world()
    return sum(
        site.gpus * site.speed_factor * HOURS_PER_YEAR for _, site in _sites(participant, rules, world)
    )


def opened_hours_per_quarter(participant: str, rules: Rules, world: World | None = None) -> float:
    """Capacity opened to the network: floor(gpus x max_external_share) x speed_factor x quarter hours."""
    world = world or load_world()
    return sum(
        opened_gpus(node) * site.speed_factor * HOURS_PER_QUARTER
        for node, site in _sites(participant, rules, world)
    )
