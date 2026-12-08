"""A small test world: the starter's fictitious organisations and nodes. All values are simulated."""

import pytest

from peakpool.contract import Node, Participant

KLEIN, MIDDEL, GROOT, EMBED = "nl-klein-8b", "nl-middel-32b", "nl-groot-moe", "embed-nl"

PARTICIPANTS = [
    Participant("staat", "credit", ["ministerie", "uitvoering"]),  # one legal person, two sub-accounts
    Participant("provincie", "credit", ["provincie"]),
    Participant("gemeenten", "money", ["gemeenten"]),
]

NODES = [
    Node(
        "min-rc1",
        "ministerie",
        [KLEIN, MIDDEL, EMBED],
        6,
        0.40,
        flags=["dedicated_slice"],
        tariff_eur_per_gpu_hour=2.40,
    ),
    Node(
        "uvo-rc1",
        "uitvoering",
        [KLEIN, MIDDEL, GROOT, EMBED],
        12,
        0.25,
        flags=["dedicated_slice"],
        tariff_eur_per_gpu_hour=2.10,
    ),
    Node("prov-dc1", "provincie", [KLEIN, MIDDEL, EMBED], 4, 0.40, [(22, 6)], tariff_eur_per_gpu_hour=2.60),
    Node("gem-shared", "gemeenten", [KLEIN, EMBED], 2, 0.30, tariff_eur_per_gpu_hour=2.80),
    Node(
        "eu-cloud",
        None,
        [KLEIN, MIDDEL, GROOT, EMBED],
        32,
        1.0,
        kind="commercieel",
        tariff_eur_per_gpu_hour=4.50,
    ),
]


@pytest.fixture
def world():
    return {"participants": {p.id: p for p in PARTICIPANTS}, "nodes": {n.id: n for n in NODES}}
