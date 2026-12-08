# Demo script with expected results

This is the spec the demo and its tests are written against. Each step gives the input, the expected decision, the reason as the log prints it, and the credits or money line, so that every step can become a test assertion. It adds no rules: the rules come from [governance.md](../governance.md) and [process-logic.md](process-logic.md), which win if this file differs. Field names follow `LogRecord` in [peakpool/contract.py](../peakpool/contract.py).

**Everything here is simulated.** All organisations are the starter's fictitious roles, all sites are the starter's fictitious sites from `data/network.yaml`, and all token counts, times, durations and tariffs are invented test values. No real request, data or capacity figure is used. Every log line has `simulated: true` and every screen and printout says `SIMULATED`.

Values that the docs leave open are marked **(proposal)** and collected in [Proposals to confirm](#proposals-to-confirm) at the end. The runtime owner may rename any of them; if so, update this file in the same pull request.

## Order

| Step | What it shows | Part | Brief requirement |
| --- | --- | --- | --- |
| 0 | A request runs at home at once (internal routing) | Core, warm-up | M1 (internal routing) |
| 1 | No data class: refused (fail closed) | Core | Ground rule 3, M2 |
| 2 | `bijzonder` stays home and waits in the home queue | Core | Fiscal data never leaves its column |
| 3 | Home full: an `intern` batch job of `uitvoering` goes to `prov-dc1`, with reasons and rejected nodes | Core | M1 (external routing), M2, S1 |
| 4 | Displacement: the freed home GPUs run the waiting `bijzonder` work | Core | M1 (internal routing), fiscal relief |
| 5 | Tokens become credits; all balances sum to 0 | Core | M4, C2 |
| 6 | Occupancy table for every node, labelled simulated | Core | Occupancy question, X4 |
| 7a | `kritiek` stays home although another node is free | Optional | M4, kritiek rule |
| 7b | `kritiek` missing-model exception: `provincie` has no `groot`, runs at `uvo-rc1` | Optional | M4, kritiek rule |
| 8 | `vertrouwelijk` goes only to a node with a processing agreement and a free dedicated MIG slice | Optional | Data class table |
| 9 | Credits flow between two credit-track participants (the other direction) | Optional | M4 |
| 10 | Work inside one legal person: no balance change, sub-accounts only | Optional | M4, Staat rule |
| 11 | Money-track participant: money line at the executor's tariff, balances unchanged | Optional, extra | M4, two tracks |

Steps 0 to 6 run as one scenario on one simulated clock (the core fixture). Step 0 is a warm-up added in front so that the team plan numbers 1 to 6 stay the same. Steps 7a to 11 each start from their own small node fixture, so each can be tested alone. Credit balances carry over from step to step, so the final balance check covers the whole run. **(proposal)**

## Shared fixture

### Participants (settlement parties)

| `participant` | Roles (`requesting_org` values) | Track | ondergrens in fixture |
| --- | --- | --- | --- |
| `staat` (fictief) | `ministerie`, `uitvoering` | `credit` | −100 credits |
| `provincie` | `provincie` | `credit` | −100 credits |
| `gemeenten` | `gemeenten` | `money` | not used (money track) |

`staat` is one fictitious legal person with two sub-accounts (`ministerie`, `uitvoering`): work between them is internal, no balance change. It maps to no real organisation. **(proposal: participant ids, tracks, and −100 as a stand-in for "10% of capacity opened per quarter", far below any balance in this demo)**

All balances start at 0.00 credits.

### Nodes

The demo loads the starter's `data/network.yaml` unchanged, so the starter loader and tests keep working. GPU counts, speed factors, models and accepted classes below are copied from that file. The last two columns are our own config flags and live in `rules/`, never in the root `data/` (closed schemas).

| Site (starter id) | Owner role | GPUs | `speed_factor` | Models (size classes) | Accepts from others (starter) | Opened GPUs | Dedicated MIG slice for guests (`rules/`) | Processing agreement with (`rules/`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `min-rc1` | `ministerie` | 6 | 1.0 | `klein`, `middel`, `embedding` | openbaar, intern, vertrouwelijk; all tiers | 2 | no | `provincie` |
| `uvo-rc1` | `uitvoering` | 12 | 1.25 | `klein`, `middel`, `groot`, `embedding` | openbaar, intern, vertrouwelijk; all tiers | 3 | yes | `provincie` |
| `prov-dc1` | `provincie` | 4 | 1.0 | `klein`, `middel`, `embedding` | openbaar, intern, vertrouwelijk; all tiers | 1 | no | `ministerie`, `uitvoering` |
| `gem-shared` | `gemeenten` | 2 | 1.0 | `klein`, `embedding` | openbaar, intern; interactief, batch | 0 | no | none |

Opened GPUs = floor(`gpus` × `max_external_share`) from the starter file: 6 × 0.40, 12 × 0.25, 4 × 0.40, 2 × 0.30. **(proposal: rounding down to whole GPUs)** So `gem-shared` takes no guest work in this demo.

Starter models used in the `model` field: `nl-klein-8b` (`klein`), `nl-middel-32b` (`middel`), `nl-groot-moe` (`groot`), `embed-nl` (`embedding`).

**Sites outside government.** `onderzoek-ai` (research) is treated as an external provider. It has no zero data retention, so it gets no work in our runs (governance.md, research facilities), and the starter also closes it from 08:00 to 20:00. `eu-cloud` (commercial) is an external provider: it is tried only when no eligible government node exists, and only for `openbaar` and `intern`. In every step below either a government node is eligible or the data class forbids external work, so neither site runs anything.

All nodes have the same security level. Reserve windows for all nodes: 22:00 to 06:00 and weekends, so they are closed in every step below (all steps run on a weekday between 09:59 and 17:00). MIG slices and processing agreements are config flags only. Slicing is described, not built.

### Task types

| `task_type` | `size_class` |
| --- | --- |
| `classificeren` | `klein` |
| `samenvatten` | `middel` |
| `analyse` | `groot` |

**(proposal: replace with the keys of the starter's `task_models`; tests should assert on `size_class` and credits, which do not depend on the names)**

### Credit rates (from the token table)

| `size_class` | per 1M input | per 1M output |
| --- | --- | --- |
| `klein` | 0.012 | 0.04 |
| `middel` | 0.04 | 0.10 |
| `groot` | 0.12 | 0.26 |
| `embedding` | 0.001 | none |

`credits = tokens_in / 1,000,000 × input rate + tokens_out / 1,000,000 × output rate`. 1 credit = 1 reference GPU-hour (`speed_factor` 1.0, the starter's unit); the simulated table uses an H100 as the reference card. Tests compare credits with an absolute tolerance of 1e-9. **(proposal)**

### Routing conventions used for the assertions

- **Request ids.** Every request has a `request_id`, given in its input table.
- **Decision values:** `refused`, `wait`, `run_home`, `run_network`, `external`. **(proposal; the runtime owner picks the final values)**
- **One log line per request, at its final outcome.** `wait` is logged only for a request that is still waiting when the run ends. A request that waited and then ran gets one line with its final outcome (`run_home` or `run_network`) and its waiting time in `queue_wait_s`. While a request waits, tests assert on the home queue, which the occupancy table prints. **(proposal: field name `queue_wait_s`)**
- **Node checks run in this order**, and `rejected_nodes` gives the first check that fails for each node: data class (including processing agreement and dedicated slice for `vertrouwelijk`), urgency tier accepted, security level, model class, admission, reserve window. **(proposal)**
- **Admission at the receiving node.** A guest request that needs one GPU is admitted only if admission = min(free GPUs, opened GPUs − guest GPUs in use) is at least 1. The reason when it fails is "no free capacity opened to the network".
- **Minimum gain.** A request moves only if the gain is at least `min_gain` for its urgency tier. `min_gain` per tier lives in `rules/`; its values come from governance.md (routing, choice of node). This script only refers to `min_gain[batch]` and `min_gain[interactief]`, and tests read the value from the rules config.
- **Durations** are fixture values in reference minutes. Wall-clock time on a node = reference time / `speed_factor`, so 50 reference minutes take 40 minutes on `uvo-rc1` (1.25). Work at another government node adds the starter's `transfer_overhead_s.federatie` of 1 s. Expected completion = expected start + wall-clock duration (+ 1 s when it runs elsewhere).
- `rejected_nodes` entries are `{"node": ..., "reason": ...}`. They list every site the router checked. Sites outside government are checked only when no government node is eligible. The reason strings are proposals; tests should assert on the key phrase shown in bold.
- `credits` is filled for every executed request, also for own work at home (metering). `settle()` books nothing for work a role runs on its own node.

## Core scenario (steps 0 to 6)

### Core fixture at 10:00 (simulated clock)

| Site | Busy GPUs | Free GPUs | Opened GPUs | Guest GPUs in use | Admission | Home queue |
| --- | --- | --- | --- | --- | --- | --- |
| `uvo-rc1` | 12 of 12, own work | 0 | 3 | 0 | 0 | empty |
| `min-rc1` | 6 of 6, own work | 0 | 2 | 0 | 0 | empty |
| `prov-dc1` | 1 of 4, own work | 3 | 1 | 0 | 1 | empty |
| `gem-shared` | 0 of 2 | 2 | 0 | 0 | 0 | empty |

Seeded own jobs on `uvo-rc1` finish at **10:30, 11:10 and 11:45**, one GPU each. The other nine GPUs stay busy past 13:00. The router knows these expected free times from the node status.

### Step 0. A request runs at home at once

| Input | Value |
| --- | --- |
| Time | 09:59:00 |
| `request_id` | `L1` |
| `requesting_org` / `participant` | `gemeenten` / `gemeenten` |
| `data_class` / `urgency` | `openbaar` / `interactief` |
| `task_type` / `size_class` | `classificeren` / `klein` |
| Tokens | 200,000 in, 50,000 out |
| Duration (fixture) | 30 reference seconds, so it ends at 09:59:30 on `gem-shared`, before the 10:00 fixture |

**Expected log line**

| Field | Value |
| --- | --- |
| `decision` | `run_home` |
| `executing_node` / `executing_participant` | `gem-shared` / `gemeenten` |
| `model` / `model_reason` | `nl-klein-8b` / "task table: classificeren → klein" |
| `routing_reason` | "**free home GPU**: own capacity first" |
| `rejected_nodes` | `[]` (network nodes are not evaluated when home has room) |
| `queue_wait_s` | 0 |
| `executed_share` | 1.0 |
| `credits` | 0.2 × 0.012 + 0.05 × 0.04 = **0.0044** |

**Settlement:** none (own work at home). Balances unchanged.

**Simulated:** the request, the gateway and the node.

### Step 1. No data class: refused (fail closed)

| Input | Value |
| --- | --- |
| Time | 10:00:00 |
| `request_id` | `F1` |
| `requesting_org` / `participant` | `ministerie` / `staat` |
| `data_class` | missing |
| `urgency` | `interactief` |
| `task_type` | `classificeren` |
| Tokens | not counted |

**Expected log line**

| Field | Value |
| --- | --- |
| `decision` | `refused` |
| `executing_node`, `executing_participant` | `null` |
| `routing_reason` | "refused: **no data class** (fail closed)" |
| `rejected_nodes` | `[]` |
| `tokens_in`, `tokens_out`, `executed_share`, `credits` | 0, 0, 0, 0 |

**Settlement:** none. No credits, no money line.

**Simulated:** the request and the gateway. The requesting org is set by the gateway from config; gateway authentication (FSC) is described, not built.

### Step 2. `bijzonder` stays home and waits

| Input | Value |
| --- | --- |
| Time | 10:00:30 |
| `request_id` | `B1` |
| `requesting_org` / `participant` | `uitvoering` / `staat` |
| `data_class` | `bijzonder` |
| `urgency` | `batch` |
| `task_type` / `size_class` | `analyse` / `groot` |
| Tokens | 5,000,000 in, 500,000 out |
| Duration (fixture) | 100 reference minutes = **80 min** on `uvo-rc1` |

**Expected decision:** wait in the home queue of `uvo-rc1`, position 1. No other site is eligible, and no external provider is tried. Expected start 10:30.

Assertion at 10:01: home queue of `uvo-rc1` = `[B1]`.

`rejected_nodes` for B1 (printed in its final line, step 4):

| node | reason |
| --- | --- |
| `min-rc1` | "**bijzonder never leaves its owner**" |
| `prov-dc1` | "**bijzonder never leaves its owner**" |
| `gem-shared` | "**bijzonder never leaves its owner**" |
| `onderzoek-ai` | "**bijzonder never leaves its owner**" |
| `eu-cloud` | "**bijzonder never leaves its owner**" |

Note: `min-rc1` belongs to the same legal person (`staat`) and is still rejected. The owner is the role, not the legal person.

**Settlement:** none (own work).

**Simulated:** the request, the queue and the seeded busy GPUs.

### Step 3. Home full: `intern` batch goes to `prov-dc1`

| Input | Value |
| --- | --- |
| Time | 10:01:00 |
| `request_id` | `I1` |
| `requesting_org` / `participant` | `uitvoering` / `staat` |
| `data_class` | `intern` |
| `urgency` | `batch` |
| `task_type` / `size_class` | `samenvatten` / `middel` |
| Tokens | 20,000,000 in, 2,000,000 out |
| Duration (fixture) | 50 reference minutes: 40 min on `uvo-rc1`, 50 min on `prov-dc1` |

**Expected completion**

| Option | Expected start | Expected completion |
| --- | --- | --- |
| Home `uvo-rc1` | 11:10 (the 10:30 GPU goes to B1, which is ahead in the batch queue) | 11:50:00 |
| `prov-dc1` | 10:01:00 (admission = min(3 free, 1 opened − 0 in use) = 1) | 10:51:01 (50 min + 1 s transfer overhead) |

Gain 58 min 59 s, at least `min_gain[batch]`, so the request moves.

**Expected log line**

| Field | Value |
| --- | --- |
| `decision` | `run_network` |
| `executing_node` / `executing_participant` | `prov-dc1` / `provincie` |
| `model` / `model_reason` | `nl-middel-32b` / "task table: samenvatten → middel" |
| `routing_reason` | "**no free home GPU**; earliest completion at prov-dc1 (10:51:01 vs 11:50:00 at home), **gain 58 min 59 s ≥ min_gain batch**" |
| `rejected_nodes` | `[{"node": "min-rc1", "reason": "no free capacity opened to the network"}, {"node": "gem-shared", "reason": "model class middel not hosted"}]` |
| `queue_wait_s` | 0 |
| `tokens_in` / `tokens_out` | 20,000,000 / 2,000,000 |
| `executed_share` | 1.0 |
| `credits` | 20 × 0.04 + 2 × 0.10 = **1.00** |

`onderzoek-ai` and `eu-cloud` are not checked, because a government node is eligible.

**Settlement:** both sides on the credit track, requester stays above its ondergrens: credits. `staat` −1.00, `provincie` +1.00.

**Simulated:** both gateways, the cross-organisation call (M1), node status, token counts. Slot confirmation is described, not built: in the demo, admission at the receiving node is the check above.

### Step 4. Displacement: freed home GPUs run `bijzonder`

A second `bijzonder` request arrives while B1 waits.

| Input | Value |
| --- | --- |
| Time | 10:20:00 |
| `request_id` | `B2` |
| `requesting_org` / `participant` | `uitvoering` / `staat` |
| `data_class` / `urgency` | `bijzonder` / `batch` |
| `task_type` / `size_class` | `analyse` / `groot` |
| Tokens | 2,000,000 in, 200,000 out |
| Duration (fixture) | 50 reference minutes = **40 min** on `uvo-rc1` |

**Minute by minute on `uvo-rc1`** (only the three seeded GPUs change; the other nine stay busy past 13:00)

| Time | With PeakPool rules (I1 ran at `prov-dc1`) | Counterfactual: I1 stayed home |
| --- | --- | --- |
| 10:21 | queue `[B1, B2]` | queue `[B1, I1, B2]` |
| 10:30 | GPU free: **B1 starts** (until 11:50) | GPU free: B1 starts (until 11:50) |
| 11:10 | GPU free: **B2 starts** (until 11:50) | GPU free: I1 starts (until 11:50) |
| 11:45 | GPU free: nothing waiting, free for other own work | GPU free: B2 starts (until 12:25) |
| 11:50 | B1 and B2 done | B1 and I1 done |
| 12:25 | | B2 done |

No GPU frees between 11:10 and 11:45 in either column: B1 runs until 11:50, after the 11:45 seeded release, so it cannot hand its GPU to B2 earlier. B2 starts **35 minutes earlier** (11:10 instead of 11:45) and finishes 35 minutes earlier (11:50 instead of 12:25) because I1 left. The counterfactual is printed as a comparison line, not run. **(proposal)**

**Expected log lines** (written when each request completes)

| Field | B1 | B2 |
| --- | --- | --- |
| `decision` | `run_home` | `run_home` |
| `executing_node` / `executing_participant` | `uvo-rc1` / `staat` | `uvo-rc1` / `staat` |
| `model` | `nl-groot-moe` | `nl-groot-moe` |
| `routing_reason` | "**bijzonder never leaves its owner**; waited in home queue, started 10:30" | "**bijzonder never leaves its owner**; waited in home queue, started 11:10" |
| `rejected_nodes` | as in step 2 | same five sites, same reason |
| `queue_wait_s` | 1770 (10:00:30 to 10:30:00) | 3000 (10:20:00 to 11:10:00) |
| `credits` | 5 × 0.12 + 0.5 × 0.26 = **0.73** | 2 × 0.12 + 0.2 × 0.26 = **0.292** |

**Settlement:** none (own work at home). Balances unchanged.

**Simulated:** seeded job completions on `uvo-rc1`, queue, token counts.

### Step 5. Tokens become credits, balances sum to 0

Run `settle()` on the log of steps 0 to 4.

| Output | Expected |
| --- | --- |
| `balances` | `staat` −1.00, `provincie` +1.00, `gemeenten` 0.00 |
| Sum of balances | **0.00** |
| `money_lines` | `[]` |
| `internal_lines` | `[]` |

Only I1 changes balances. F1 is refused, and L1, B1 and B2 are own work at home.

**Simulated:** all token counts and the token table values (benchmark × 3, our estimate).

### Step 6. Occupancy table

Printed at 10:05, from the same node status the router reads.

```
SIMULATED: occupancy at 10:05 (no real capacity figures)
node        participant  gpus  busy  free  opened  guest_in_use  admission  reserve_window  queue
uvo-rc1     staat        12    12    0     3       0             0          closed          1
min-rc1     staat        6     6     0     2       0             0          closed          0
prov-dc1    provincie    4     2     2     1       1             0          closed          0
gem-shared  gemeenten    2     0     2     0       0             0          closed          0
SIMULATED: outside government: onderzoek-ai closed 08:00-20:00, eu-cloud external provider (not counted)
```

Assertions: one row per government node, `uvo-rc1` queue = 1 (B1), `prov-dc1` busy = 2 (own job + I1) and admission = 0 (its one opened GPU is in use), and the first line contains `SIMULATED`. **(proposal: column names)**

**Simulated:** every number in the table. Shown as a table, not a live map.

## Optional steps (only after the core runs)

### Step 7a. `kritiek` stays home

Fixture at 14:00: `uvo-rc1` 12 of 12 busy, including its kritiek reserve GPU, which runs an earlier own kritiek job until 14:20. `min-rc1` has 1 free GPU opened to the network and hosts `middel`.

| Input | Value |
| --- | --- |
| `request_id` | `K1` |
| `requesting_org` / `participant` | `uitvoering` / `staat` |
| `data_class` / `urgency` | `intern` / `kritiek` |
| `task_type` / `size_class` | `samenvatten` / `middel` |
| Tokens | 500,000 in, 100,000 out |
| Duration (fixture) | 10 reference minutes = 8 min on `uvo-rc1` |

**Expected decision:** wait at home, position 1 in the home queue (kritiek goes before any waiting batch). Starts 14:20 on `uvo-rc1`, ends 14:28. The free GPU at `min-rc1` is not used.

| Field | Value |
| --- | --- |
| `decision` | `run_home` |
| `executing_node` | `uvo-rc1` |
| `model` | `nl-middel-32b` |
| `routing_reason` | "**kritiek stays home**: own model of class middel exists, capacity shortage is not an exception; waited, started 14:20" |
| `rejected_nodes` | `[]` (network nodes are not evaluated for kritiek) |
| `queue_wait_s` | 1200 |
| `credits` | 0.5 × 0.04 + 0.1 × 0.10 = **0.03** |

**Settlement:** none (own work).

**Simulated:** the kritiek label (quota and audit are described, not built), reserve, queue.

### Step 7b. `kritiek` missing-model exception

This is the example in governance.md (prototype work plan): the Provincie (fictief) has no large model, so its kritiek analysis runs at `uvo-rc1`.

Fixture at 14:30: `prov-dc1` hosts no `groot`. `uvo-rc1` has 11 of 12 GPUs busy with own batch work and 1 free; its own kritiek queue is empty; missing-model kritiek guests in use: 0 of 1 (10% of 12 GPUs = 1.2, rounded down to 1). `min-rc1` has 1 free GPU opened. `gem-shared` is free.

| Input | Value |
| --- | --- |
| `request_id` | `K2` |
| `requesting_org` / `participant` | `provincie` / `provincie` |
| `data_class` / `urgency` | `intern` / `kritiek` |
| `task_type` / `size_class` | `analyse` / `groot` |
| Tokens | 500,000 in, 100,000 out |
| Duration (fixture) | 10 reference minutes = 8 min on `uvo-rc1`, ends 14:38:01 |

| Field | Value |
| --- | --- |
| `decision` | `run_network` |
| `executing_node` / `executing_participant` | `uvo-rc1` / `staat` |
| `model` | `nl-groot-moe` |
| `routing_reason` | "**kritiek missing-model exception**: own node prov-dc1 has no model of class groot; host own kritiek queue empty; within 10% of host capacity (0 of 1 GPU used)" |
| `rejected_nodes` | `[{"node": "min-rc1", "reason": "model class groot not hosted"}, {"node": "gem-shared", "reason": "tier kritiek not accepted"}]` |
| `queue_wait_s` | 0 |
| `credits` | 0.5 × 0.12 + 0.1 × 0.26 = **0.086** |

Sites outside government are not checked: the exception lets kritiek run only at another participant. Admission also passes: min(1 free, 3 opened − 0 in use) = 1.

**Settlement:** credits, like any other work. `provincie` −0.086, `staat` +0.086. Running balances: `staat` −0.914, `provincie` +0.914. The request counts against the kritiek quota of `provincie` (quota not set yet, described, not built).

**Simulated:** the kritiek label, the 10% cap, node status, token counts.

### Step 8. `vertrouwelijk` only with a processing agreement and a dedicated slice

Fixture at 15:00: `prov-dc1` 4 of 4 busy, first free GPU 15:40. `uvo-rc1` has 1 free dedicated MIG slice opened to the network. `min-rc1` has free capacity but no dedicated slice. `gem-shared` is free.

| Input | Value |
| --- | --- |
| `request_id` | `V1` |
| `requesting_org` / `participant` | `provincie` / `provincie` |
| `data_class` / `urgency` | `vertrouwelijk` / `interactief` |
| `task_type` / `size_class` | `samenvatten` / `middel` |
| Tokens | 1,000,000 in, 200,000 out |
| Duration (fixture) | 25 reference seconds: 25 s at home, 20 s on `uvo-rc1` |

Expected completion: home 15:40:25, `uvo-rc1` 15:00:21 (20 s + 1 s transfer overhead). Gain 40 min 4 s, at least `min_gain[interactief]`.

| Field | Value |
| --- | --- |
| `decision` | `run_network` |
| `executing_node` / `executing_participant` | `uvo-rc1` / `staat` |
| `model` | `nl-middel-32b` |
| `routing_reason` | "no free home GPU; **vertrouwelijk on dedicated MIG slice** at uvo-rc1, gain 40 min 4 s ≥ min_gain interactief" |
| `rejected_nodes` | `[{"node": "min-rc1", "reason": "vertrouwelijk needs a dedicated MIG slice or GPU: none free"}, {"node": "gem-shared", "reason": "data class vertrouwelijk not accepted"}]` |
| `queue_wait_s` | 0 |
| `credits` | 1 × 0.04 + 0.2 × 0.10 = **0.06** |

`gem-shared` is rejected by the starter's own `accepts_from_others`, before the processing agreement is checked.

**Settlement:** credits. `provincie` −0.06, `staat` +0.06. Running balances: `staat` −0.854, `provincie` +0.854.

**Simulated:** the MIG slice and the processing agreement are config flags in `rules/`; slicing is described, not built.

### Step 9. Credits between two credit-track participants

This uses the worked example from the token table. Fixture at 15:30: `uvo-rc1` has 1 free GPU opened to the network, no guest work in use. `prov-dc1` and `min-rc1` do not host `groot`.

| Input | Value |
| --- | --- |
| `request_id` | `C1` |
| `requesting_org` / `participant` | `provincie` / `provincie` |
| `data_class` / `urgency` | `openbaar` / `batch` |
| `task_type` / `size_class` | `analyse` / `groot` |
| Tokens | 20,000,000 in, 2,000,000 out |
| Duration (fixture) | 60 reference minutes = 48 min on `uvo-rc1`, ends 16:18:01 |

| Field | Value |
| --- | --- |
| `decision` | `run_network` |
| `executing_node` / `executing_participant` | `uvo-rc1` / `staat` |
| `model` | `nl-groot-moe` |
| `routing_reason` | "**own node has no model of class groot**; earliest completion at uvo-rc1" |
| `rejected_nodes` | `[{"node": "min-rc1", "reason": "model class groot not hosted"}, {"node": "gem-shared", "reason": "model class groot not hosted"}]` |
| `queue_wait_s` | 0 |
| `credits` | 20 × 0.12 + 2 × 0.26 = **2.92** |

This is batch work, so it is ordinary routing, not the kritiek exception. Home cannot run it at all, so there is no gain comparison with home.

**Settlement:** credits. `provincie` −2.92, `staat` +2.92. Running balances: `staat` +2.066, `provincie` −2.066, sum 0.000. Both stay above −100.

**Simulated:** token counts, node status.

### Step 10. Inside one legal person: no balance change

Fixture at 16:00: `uvo-rc1` 12 of 12 busy, first free GPU 16:50; `min-rc1` has 1 free GPU opened; `prov-dc1` has none free.

| Input | Value |
| --- | --- |
| `request_id` | `S1` |
| `requesting_org` / `participant` | `uitvoering` / `staat` |
| `data_class` / `urgency` | `intern` / `batch` |
| `task_type` / `size_class` | `samenvatten` / `middel` |
| Tokens | 4,000,000 in, 400,000 out |
| Duration (fixture) | 30 reference minutes: 24 min on `uvo-rc1`, 30 min on `min-rc1` |

Expected completion: home 17:14:00, `min-rc1` 16:30:01. Gain 43 min 59 s.

| Field | Value |
| --- | --- |
| `decision` | `run_network` |
| `executing_node` / `executing_participant` | `min-rc1` / `staat` |
| `model` | `nl-middel-32b` |
| `routing_reason` | "no free home GPU; earliest completion at min-rc1 (16:30:01 vs 17:14:00 at home), gain 43 min 59 s ≥ min_gain batch" |
| `rejected_nodes` | `[{"node": "prov-dc1", "reason": "no free capacity opened to the network"}, {"node": "gem-shared", "reason": "model class middel not hosted"}]` |
| `queue_wait_s` | 0 |
| `credits` | 4 × 0.04 + 0.4 × 0.10 = **0.20** |

**Settlement:** internal. Balances unchanged (`staat` stays +2.066). One `internal_lines` entry: sub-account `uitvoering` −0.20, sub-account `ministerie` +0.20, management information only, no money.

**Simulated:** the legal person `staat` and its sub-accounts.

### Step 11. Money track (extra)

Fixture at 16:30: `gem-shared` 2 of 2 busy until 18:00; `prov-dc1` has 1 free GPU opened; `min-rc1` and `uvo-rc1` have none free. Cost tariff of `prov-dc1` in the fixture: 3.00 EUR per reference GPU-hour, simulated. The starter's `tariff_eur_per_gpu_hour` is not used for settlement, because in our model nobody sets a price by hand. **(proposal; in the real run the value comes from `compute_tariffs`)**

| Input | Value |
| --- | --- |
| `request_id` | `G1` |
| `requesting_org` / `participant` | `gemeenten` / `gemeenten` (money track) |
| `data_class` / `urgency` | `openbaar` / `batch` |
| `task_type` / `size_class` | `classificeren` / `klein` |
| Tokens | 10,000,000 in, 1,000,000 out |
| Duration (fixture) | 20 reference minutes |

Expected completion: home 18:20:00, `prov-dc1` 16:50:01. Gain 89 min 59 s.

| Field | Value |
| --- | --- |
| `decision` | `run_network` |
| `executing_node` / `executing_participant` | `prov-dc1` / `provincie` |
| `model` | `nl-klein-8b` |
| `routing_reason` | "no free home GPU; earliest completion at prov-dc1 (16:50:01 vs 18:20:00 at home), gain 89 min 59 s ≥ min_gain batch" |
| `rejected_nodes` | `[{"node": "min-rc1", "reason": "no free capacity opened to the network"}, {"node": "uvo-rc1", "reason": "no free capacity opened to the network"}]` |
| `queue_wait_s` | 0 |
| `credits` | 10 × 0.012 + 1 × 0.04 = **0.16** |

**Settlement:** money, because one side is on the money track. One `money_lines` entry: payer `gemeenten`, payee `provincie`, 0.16 credits × 3.00 EUR = **0.48 EUR**, on the monthly invoice. Balances unchanged.

**Simulated:** the tariff, the invoice (no money moves), token counts.

## Final settlement check (whole run)

`settle()` on the log of steps 0 to 11:

| Output | Expected |
| --- | --- |
| `balances` | `staat` +2.066, `provincie` −2.066, `gemeenten` 0.000 |
| Sum | **0.000** |
| `internal_lines` | 1 (step 10) |
| `money_lines` | 1 (step 11), 0.48 EUR |

Check: `staat` = −1.00 (I1) + 0.086 (K2) + 0.06 (V1) + 2.92 (C1) = +2.066. If only steps 0 to 6 run, the check in step 5 applies instead.

## What is simulated, per brief item

- **M1:** routing between `uitvoering` and `provincie` (step 3) and inside one organisation (steps 0 and 4) runs between simulated gateways on one machine. No real organisation is connected.
- **X4:** every log line has `simulated: true`; the occupancy table and the settlement printout start with `SIMULATED`. The README lists as described, not built: slot booking, signed hash-chained log, dedicated MIG slices, gateway authentication, emergency mode, year-end settlement run, high-risk log filter, leased node.

## Proposals to confirm

The docs leave these open. Each value above is a proposal for the demo fixture and can change without changing any rule.

1. Participant ids and tracks: `staat` (credit, sub-accounts `ministerie` and `uitvoering`), `provincie` (credit), `gemeenten` (money).
2. ondergrens of −100 credits in the fixture, as a stand-in for 10% of capacity opened per quarter.
3. Opened GPUs = floor(`gpus` × `max_external_share`) from the starter file, and the 10% kritiek cap rounded down to whole GPUs.
4. Dedicated MIG flags and processing agreements per site, kept in `rules/`.
5. Task type names and their size classes (replace with the starter's `task_models`).
6. `decision` values: `refused`, `wait`, `run_home`, `run_network`, `external`.
7. One log line per request at its final outcome, `wait` only for requests still waiting at the end, waiting time in `queue_wait_s`.
8. Order of node checks, and the reason strings (tests match the bold key phrase).
9. `credits` filled for own work at home, ignored by `settle()`.
10. Simulated clock, seeded free times on `uvo-rc1`, durations in reference minutes.
11. The step 4 counterfactual is a printed comparison, not a second run.
12. Cost tariff of 3.00 EUR for `prov-dc1` in the step 11 fixture.
13. Optional steps start from their own node fixture but carry balances over.
14. Occupancy table column names, and only government nodes as rows.
15. Credit tolerance 1e-9 in tests.
