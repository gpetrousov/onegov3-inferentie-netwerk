"""Token table and credits_for (rules/token_table.yaml). Pure function, simulated data only."""

from functools import lru_cache
from pathlib import Path

import yaml

from peakpool.plugins.rules import RULES_DIR


def load_token_table(rules_dir: Path | None = None) -> dict[str, tuple[float, float | None]]:
    """{size_class: (input rate, output rate or None)} in credits per 1M tokens, read as it is."""
    raw = yaml.safe_load((Path(rules_dir or RULES_DIR) / "token_table.yaml").read_text(encoding="utf-8"))
    return {
        size: (float(row["input"]), None if row.get("output") is None else float(row["output"]))
        for size, row in raw["rates"].items()
    }


@lru_cache(maxsize=1)
def _default_table():
    return load_token_table()


def credits_for(size_class: str, tokens_in: int, tokens_out: int, table=None) -> float:
    """credits = tokens_in / 1M x input rate + tokens_out / 1M x output rate, for the model actually used."""
    table = table or _default_table()
    if size_class not in table:
        raise KeyError(f"no token rate for size class {size_class!r}")
    if tokens_in < 0 or tokens_out < 0:
        raise ValueError("token counts cannot be negative")
    rate_in, rate_out = table[size_class]
    if rate_out is None and tokens_out:
        raise ValueError(f"size class {size_class} has no output tokens, got {tokens_out}")
    return tokens_in / 1_000_000 * rate_in + tokens_out / 1_000_000 * (rate_out or 0.0)
