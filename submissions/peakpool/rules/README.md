# Rules

Every rule and parameter of PeakPool as config (owner: rules owner). All values are simulated, and every file starts with `simulated: true`. Change a value here and an outcome changes; no number lives in the code.

| File | What it holds | Sub-issue |
| --- | --- | --- |
| `parameters.yaml` | Every tunable value (ondergrens, plafond, minimum gain, kritiek share, pause thresholds, utilisation norm, log fields and retention) and the lawyer switches, each with the question it belongs to | #17 |
| `data_classes.yaml` | Where each data class may run: own node, another organisation, external; processing agreement, dedicated slice | #11 |
| `external_providers.yaml` | The five conditions for an external provider and our flags per external site | #12 |
| `urgency.yaml` | Urgency ranks for the queue; every price multiplier 1.0 (documented, not read) | #13 |
| `models.yaml` | Model per size class. The task to size table is the starter's `task_models`, read unchanged | #14 |
| `participants.yaml` | Participants (legal persons), sub-accounts, track per year, tariff inputs | #15 |
| `nodes.yaml` | Our flags per starter site: status, security level, kritiek reserve, reserve windows, dedicated slice, processing agreements, pause statistics | #16 |
| `token_table.yaml` | Credits per 1M input and output tokens per size class (simulated, H100 as reference card) | #28 |
| `tariff_inputs.md` | Sources and arithmetic behind the simulated `tariff_inputs` in `participants.yaml` | #29 |

## How it is read

`peakpool/plugins/rules.py` has `load_rules()`. It reads these files plus the starter's `data/network.yaml` and `data/policy.yaml` (unchanged) and returns one `Rules` object with `Participant` and `Node` objects from `peakpool/contract.py`. It reads the files as they are, without checking types or ranges. It does refuse one hard invariant: `bijzonder` allowed outside its owner.

GPUs, models, owner, accepted data classes and tiers, properties and capacity opened come from the starter's `data/network.yaml`, so nothing is copied twice. Opened GPUs = floor(`gpus` × `max_external_share`).

## Rule checks

Pure functions in `peakpool/plugins/`, never calling a model, each returning `(outcome, reason)` with outcome `allow`, `deny` or `wait`:

| Module | Functions |
| --- | --- |
| `data_class.py` | `check(request, node, rules)` |
| `external.py` | `check(request, node, rules)` |
| `urgency.py` | `queue_order(requests, rules)`, `tier_check(request, node, rules)`, `gain_is_enough(urgency, gain_s, rules)`, `kritiek_may_leave(request, size_class, rules)` |
| `models.py` | `check(request, node, rules, size_class)`; the size class comes from `peakpool/router/intake.py` |
| `participants.py` | `participant_of`, `same_legal_person(a, b, rules)`, `track_of`, `has_own_nodes` |
| `capacity.py` | `NodeStatus`, `security_check(request, node, rules)`, `check(request, node, rules, status)`, `window_open` |
| `eligibility.py` | `check(request, node, rules, size_class, status)`: all node checks in the order of `docs/demo-script.md`, first failing reason |

Changes against the plan in the sub-issues: no JSON schemas in `schema/` and no validation in the loader. `models.check` and `capacity.check` take one extra argument (size class, node status), because the contract's `Node` has no runtime status.
