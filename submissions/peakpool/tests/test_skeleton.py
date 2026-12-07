"""Smoke tests: our package imports, and the starter package it builds on loads its data."""

from inferentienet.model import load_world

import peakpool


def test_peakpool_imports():
    assert peakpool.__version__


def test_starter_world_loads():
    world = load_world()
    assert {"ministerie", "uitvoering", "provincie", "gemeenten"} <= set(world.network.organisations)
