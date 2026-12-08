"""A small test world: the starter's four fictitious organisations as three participants, and their nodes.

Node ids, GPU counts, models, tariffs and opened shares follow the starter's data/network.yaml. Tracks,
reserve shares, reserve windows and flags are ours. All values are simulated.
"""

import pytest

from peakpool.contract import Node, Participant, ReserveWindow, RoutingState

KLEIN, MIDDEL, GROOT, EMBED = "nl-klein-8b", "nl-middel-32b", "nl-groot-moe", "embed-nl"
GOV_FLAGS = frozenset({"eu_jurisdiction", "no_training", "zdr"})


def make_participants() -> dict[str, Participant]:
    participants = [
        # Ministerie and Uitvoering are one legal person: one participant, two sub-accounts.
        Participant("staat", "Staat (fictief)", "credit", ("ministerie", "uitvoering"), has_nodes=True),
        Participant("provincie", "Provincie (fictief)", "credit", ("provincie",), has_nodes=True),
        Participant(
            "gemeenten", "Gemeentelijke samenwerking (fictief)", "money", ("gemeenten",), has_nodes=True
        ),
    ]
    return {p.id: p for p in participants}


def make_nodes() -> dict[str, Node]:
    nodes = [
        Node(
            id="min-rc1",
            owner="ministerie",
            kind="overheid",
            gpus=6,
            models=(KLEIN, MIDDEL, EMBED),
            security_level="BIO2",
            capacity_opened=0.40,
            reserve_share=0.20,
            flags=GOV_FLAGS | {"dedicated_slice"},
            tariff_eur_per_gpu_hour=2.40,
        ),
        Node(
            id="uvo-rc1",
            owner="uitvoering",
            kind="overheid",
            gpus=12,
            models=(KLEIN, MIDDEL, GROOT, EMBED),
            security_level="BIO2",
            capacity_opened=0.25,
            reserve_share=0.30,
            flags=GOV_FLAGS | {"dedicated_slice"},
            tariff_eur_per_gpu_hour=2.10,
        ),
        Node(
            id="prov-dc1",
            owner="provincie",
            kind="overheid",
            gpus=4,
            models=(KLEIN, MIDDEL, EMBED),
            security_level="BIO2",
            capacity_opened=0.40,
            reserve_share=0.25,
            reserve_windows=(ReserveWindow(22, 6),),
            flags=GOV_FLAGS,
            tariff_eur_per_gpu_hour=2.60,
        ),
        Node(
            id="gem-shared",
            owner="gemeenten",
            kind="overheid",
            gpus=2,
            models=(KLEIN, EMBED),
            security_level="BIO2",
            capacity_opened=0.30,
            flags=GOV_FLAGS,
            tariff_eur_per_gpu_hour=2.80,
        ),
        # Outside the federation: openbaar and intern only, under the external-provider conditions.
        Node(
            id="eu-cloud",
            owner=None,
            kind="commercieel",
            gpus=32,
            models=(KLEIN, MIDDEL, GROOT, EMBED),
            security_level=None,
            capacity_opened=1.0,
            flags=GOV_FLAGS,
            tariff_eur_per_gpu_hour=4.50,
        ),
    ]
    return {n.id: n for n in nodes}


@pytest.fixture
def params() -> dict:
    # Minimum gain before work moves away from home (legal doc v2): 2 s interactive, 10 min batch.
    return {"min_gain_s": {"interactief": 2.0, "batch": 600.0}}


@pytest.fixture
def world(params) -> RoutingState:
    return RoutingState(participants=make_participants(), nodes=make_nodes(), params=params)
