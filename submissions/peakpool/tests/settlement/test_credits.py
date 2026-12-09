"""Sub-issue: token table and credits_for."""

import shutil

import pytest
import yaml

from peakpool.plugins.rules import RULES_DIR
from peakpool.settlement.credits import credits_for, load_token_table


def test_worked_example_large_model():
    assert credits_for("groot", 20_000_000, 2_000_000) == pytest.approx(2.92, abs=1e-9)


@pytest.mark.parametrize(
    "size, tin, tout, expected",
    [
        ("klein", 200_000, 50_000, 0.0044),
        ("middel", 20_000_000, 2_000_000, 1.00),
        ("groot", 5_000_000, 500_000, 0.73),
        ("middel", 4_000_000, 400_000, 0.20),
        ("klein", 10_000_000, 1_000_000, 0.16),
        ("embedding", 1_000_000, 0, 0.001),
    ],
)
def test_demo_script_credits(size, tin, tout, expected):
    assert credits_for(size, tin, tout) == pytest.approx(expected, abs=1e-9)


def test_embedding_has_no_output_tokens():
    with pytest.raises(ValueError):
        credits_for("embedding", 1_000, 10)


def test_unknown_size_class():
    with pytest.raises(KeyError):
        credits_for("reus", 1, 1)


def test_table_change_changes_credits(tmp_path):
    shutil.copytree(RULES_DIR, tmp_path / "rules")
    path = tmp_path / "rules" / "token_table.yaml"
    raw = yaml.safe_load(path.read_text())
    raw["rates"]["groot"]["output"] = 0.52
    path.write_text(yaml.safe_dump(raw))
    table = load_token_table(tmp_path / "rules")
    assert credits_for("groot", 20_000_000, 2_000_000, table) == pytest.approx(3.44)
