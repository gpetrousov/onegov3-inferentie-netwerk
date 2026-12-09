"""Cost tariff per participant (governance.md, Cost tariff). Nobody sets a price by hand. Simulated data only.

tariff (EUR per normalised GPU-hour) = sum of the yearly cost components
                                        / (utilisation norm x available normalised GPU-hours per year)

Inputs come from tariff_inputs in rules/participants.yaml; components and norm from rules/parameters.yaml
(lawyer question 7). Run `python -m peakpool.settlement.tariff` to print the tariffs.
"""

from pathlib import Path

import yaml
from inferentienet.model import World, load_world

from peakpool.plugins.rules import RULES_DIR, Rules, load_rules
from peakpool.settlement.capacity import available_hours_per_year


def load_tariff_inputs(rules_dir: Path | None = None) -> dict[str, dict]:
    raw = yaml.safe_load((Path(rules_dir or RULES_DIR) / "participants.yaml").read_text(encoding="utf-8"))
    return {pid: (row.get("tariff_inputs") or {}) for pid, row in raw["participants"].items()}


def tariff_from_inputs(inputs: dict, available_hours: float, rules: Rules) -> float:
    """One participant's tariff. Raises ValueError if an input is missing."""
    tariff, switches = rules.params["tariff"], rules.params["switches"]
    missing = [c for c in tariff["components"] if inputs.get(c) is None]
    if missing:
        raise ValueError(f"tariff_inputs: missing {missing}")
    if available_hours <= 0:
        raise ValueError("tariff: no GPU-hours available (participant without own nodes has no tariff)")
    yearly_cost = sum(float(inputs[c]) for c in tariff["components"])
    if switches["use_actual_utilisation"]:
        utilisation = inputs.get("actual_utilisation")
        if not isinstance(utilisation, (int, float)) or not 0 < utilisation <= 1:
            raise ValueError("tariff_inputs.actual_utilisation: needed when use_actual_utilisation is true")
    else:
        utilisation = tariff["utilisation_norm"]
    return yearly_cost / (utilisation * available_hours)


def compute_tariffs(rules: Rules | None = None, inputs: dict | None = None, world: World | None = None):
    """{participant: EUR per normalised GPU-hour, or None without inputs or without own nodes}."""
    rules = rules or load_rules()
    world = world or load_world()
    inputs = load_tariff_inputs() if inputs is None else inputs
    out = {}
    for pid in rules.participants:
        try:
            out[pid] = tariff_from_inputs(
                inputs.get(pid, {}), available_hours_per_year(pid, rules, world), rules
            )
        except ValueError:
            out[pid] = None
    return out


def main() -> None:
    rules = load_rules()
    print("SIMULATED: cost tariff per participant (EUR per normalised GPU-hour, fictitious inputs)")
    print(
        f"utilisation norm {rules.params['tariff']['utilisation_norm']:.0%}, "
        f"components: {', '.join(rules.params['tariff']['components'])}"
    )
    for pid, tariff in compute_tariffs(rules).items():
        print(f"{pid:12} {'not entered' if tariff is None else f'{tariff:.2f}'}")


if __name__ == "__main__":
    main()
