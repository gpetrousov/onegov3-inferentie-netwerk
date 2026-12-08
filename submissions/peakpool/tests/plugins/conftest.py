"""Fixtures for the rule checks: the real files in rules/ and the starter's network. All values simulated."""

from datetime import datetime

import pytest

from peakpool.contract import Request
from peakpool.plugins.rules import load_rules

WEDNESDAY_10 = datetime(2026, 12, 9, 10, 1)  # demo day, inside working hours: reserve windows closed
WEDNESDAY_23 = datetime(2026, 12, 9, 23, 0)  # inside the 22:00-06:00 window
SATURDAY_14 = datetime(2026, 12, 12, 14, 0)  # weekend: window open all day


@pytest.fixture(scope="session")
def rules():
    return load_rules()


def req(
    org="uitvoering",
    data_class="intern",
    urgency="batch",
    task="samenvatten",
    tin=20_000_000,
    tout=2_000_000,
    rid="r1",
    arrival=0.0,
):
    return Request(rid, org, data_class, urgency, task, tin, tout, arrival)
