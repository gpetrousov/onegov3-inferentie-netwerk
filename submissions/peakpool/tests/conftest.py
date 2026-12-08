"""Shared fixture: the rules and nodes from rules/ plus the starter's data. All values are simulated."""

import pytest

from peakpool.plugins.rules import load_rules


@pytest.fixture(scope="session")
def rules():
    return load_rules()
