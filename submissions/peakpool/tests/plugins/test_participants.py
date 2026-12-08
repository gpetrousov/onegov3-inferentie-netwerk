"""Sub-issue: participant register, tracks and legal persons."""

import pytest

from peakpool.plugins import participants


def test_register_loads_into_participant(rules):
    staat = rules.participants["staat"]
    assert staat.track == "credit" and staat.sub_accounts == ["ministerie", "uitvoering"]
    assert rules.participants["provincie"].track == "credit"
    assert rules.participants["gemeenten"].track == "money"


def test_same_legal_person(rules):
    assert participants.same_legal_person("ministerie", "uitvoering", rules) is True
    assert participants.same_legal_person("uitvoering", "staat", rules) is True
    assert participants.same_legal_person("uitvoering", "provincie", rules) is False
    assert participants.same_legal_person("provincie", "gemeenten", rules) is False


def test_participant_of_and_track(rules):
    assert participants.participant_of("ministerie", rules) == "staat"
    assert participants.track_of("gemeenten", rules) == "money"
    with pytest.raises(KeyError):
        participants.participant_of("Gemeente X", rules)


def test_every_participant_in_the_register_has_own_nodes(rules):
    assert all(participants.has_own_nodes(p, rules) for p in rules.participants)
