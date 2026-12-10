# Demo script with expected results

This is the spec the demo and its tests are written against. Each step gives the input, the expected decision, the reason as the log prints it, and the credits or money line, so that every step can become a test assertion. It adds no rules: the rules come from [governance.md](../governance.md) and [process-logic.md](process-logic.md), which win if this file differs. Field names follow `LogRecord` in [peakpool/contract.py](../peakpool/contract.py).

**Everything here is simulated.** All organisations are the starter's fictitious roles, all sites are the starter's fictitious sites from `data/network.yaml`, and all token counts, times, durations and tariffs are invented test values. No real request, data or capacity figure is used. Every log line has `simulated: true` and every screen and printout says `SIMULATED`.

Steps 0 to 6 are built: `python -m peakpool.demo` prints them, and `tests/test_demo.py` asserts the values in this file. Their values follow the code. The optional steps 7a to 11 are not built yet; their values are still the original proposals, marked **(proposal)** and collected in [Proposals to confirm](#proposals-to-confirm). When an optional step is built, update it here in the same pull request.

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

Steps 0 to 6 run as one scenario on one simulated clock (the core fixture). Step 0 is a warm-up added in front so that the team plan numbers 1 to 6 stay the same. Steps 7a to 11 each start from their own small node fixture, so each can be tested alone. Credit balances carry over from step to step, so the final balance check covers the whole run. **(proposal, for the optional steps)**

## Shared fixture

### Participants (settlement parties)

| `participant` | Roles (`requesting_org` values) | Track |
| --- | --- | --- |
| `staat` (fictief) | `ministerie`, `uitvoering` | `credit` |
| `provincie` | `provincie` | `credit` |
| `gemeenten` | `gemeenten` | `money` |

From `rules/participants.yaml`. `staat` is one fictitious legal person with two sub-accounts (`ministerie`, `uitvoering`): work between them is internal, no balance change. It maps to no real organisation. All balances start at 0.00 credits.

### Nodes

The demo loads the starter's `data/network.yaml` unchanged. GPU counts, speed factors, models and accepted classes come from that file; the other columns are our config in `rules/nodes.yaml`, never in the root `data/`.

| Site (starter id) | Owner role | GPUs | `speed_factor` | Models (size classes) | Opened GPUs | Kritiek reserve GPUs | Dedicated slice for guests | Processing agreement with |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `min-rc1` | `ministerie` | 6 | 1.0 | `klein`, `middel`, `embedding` | 2 | 1 | no | `uitvoering`, `provincie` |
| `uvo-rc1` | `uitvoering` | 12 | 1.25 | `klein`, `middel`, `groot`, `embedding` | 3 | 1 | yes | `ministerie`, `provincie` |
| `prov-dc1` | `provincie` | 4 | 1.0 | `klein`, `middel`, `embedding` | 1 | 1 | no | `ministerie`, `uitvoering` |
| `gem-shared` | `gemeenten` | 2 | 1.0 | `klein`, `embedding` | 0 | 1 | no | none |

Opened GPUs = floor(`gpus` × `max_external_share`) from the starter file: 6 × 0.40, 12 × 0.25, 4 × 0.40, 2 × 0.30. So `gem-shared` takes no guest work. Only kritiek work may use the kritiek reserve GPU, so at most 11 of the 12 GPUs of `uvo-rc1` run its batch work.

Starter models used in the `model` field: `nl-klein-8b` (`klein`), `nl-middel-32b` (`middel`), `nl-groot-moe` (`groot`), `embed-nl` (`embedding`).

**Sites outside government.** `onderzoek-ai` (research) is treated as an external provider; it has no zero data retention, so it gets no work (governance.md, research facilities). `eu-cloud` (commercial) is an external provider, tried only when no government node is eligible, only for `openbaar` and `intern`, and only under the requester's own contract. We assume it always has capacity: it is never claimed and has no free-GPU check. In the core steps either a government node is eligible or the data class forbids external work, so neither site runs anything.

All nodes have the same security level. Reserve windows for all nodes: 22:00 to 06:00 and weekends, so they are closed in every step below (a Wednesday, 09:59 to 14:00). Dedicated slices and processing agreements are config flags only; slicing is described, not built.

### Task types

The starter's `task_models` table (`data/policy.yaml`), used unchanged:

| `task_type` | `size_class` |
| --- | --- |
| `classificeren` | `klein` |
| `samenvatten` | `klein` up to 8,000 input tokens per request, `middel` above |
| `analyse` | `groot` |

### Credit rates (from the token table)

| `size_class` | per 1M input | per 1M output |
| --- | --- | --- |
| `klein` | 0.012 | 0.04 |
| `middel` | 0.04 | 0.10 |
| `groot` | 0.12 | 0.26 |
| `embedding` | 0.001 | none |

`credits = tokens_in / 1,000,000 × input rate + tokens_out / 1,000,000 × output rate` (`settlement/credits.py`). Tests compare credits with an absolute tolerance of 1e-9.

### Routing conventions used for the assertions

- **Request ids.** Every request has a `request_id`, given in its input.
- **Decision values:** `refused`, `wait`, `local`, `federated`, `external` (`peakpool/contract.py`). `wait` is only a first decision: the request then runs later, at home or elsewhere.
- **One log line per request, at its final outcome:** when it has run, or when it is refused. A request that waited and then ran has one line with its final outcome; its `ts` is the time it started, so the wait is `ts` minus its arrival. A request still waiting when the run ends has no line yet.
- **Node checks run in this order** (`plugins/eligibility.py`), and `rejected_nodes` gives the first check that fails for each node: data class (including processing agreement and dedicated slice for `vertrouwelijk`), urgency tier accepted, security level, model class, admission (including the reserve window for a lent reserve).
- **Admission at the receiving node.** A guest request that needs one GPU is admitted only if admission = min(free GPUs − reserve GPUs, opened GPUs − guest GPUs in use) is at least 1. The reason when it fails is "no free capacity opened to the network". The slot claim (`router/slot_claim.py`) repeats this check as a yes or no just before the work is sent.
- **Minimum gain.** A request moves only if it finishes at least `min_gain_s` earlier elsewhere (`rules/parameters.yaml`: 2 s interactief, 600 s batch, 0 s kritiek under the missing-model exception).
- **Durations** come from the starter's model data: reference GPU-seconds for the tokens, divided by the site's `speed_factor` (`router/choose_node.py`). Work at another government node adds the starter's `transfer_overhead_s.federatie` of 1 s to the expected completion.
- `rejected_nodes` entries are `(node, reason)` pairs. They list every site the router checked; sites outside government are checked only when no government node is eligible. Tests assert on the key phrase of a reason, not the whole string.
- `credits` is filled for every executed request, also for own work at home (metering). `settle()` books nothing for work a role runs on its own node.

## Core scenario (steps 0 to 6)

Run with `python -m peakpool.demo`; `tests/test_demo.py` asserts the values below and that two runs print the same output.

### Core fixture at 09:59 (simulated clock)

| Site | Busy GPUs (own work) | GPUs come free at | Free GPUs |
| --- | --- | --- | --- |
| `uvo-rc1` | 12 of 12 | 10:30, 11:10, 11:45, the other nine at 13:30 | 0 |
| `min-rc1` | 6 of 6 | 13:30 | 0 |
| `prov-dc1` | 1 of 4 | 13:30 | 3 |
| `gem-shared` | 0 of 2 | | 2 |

### Step 0. A request runs at home at once

Input: `L1`, `gemeenten`, `openbaar`, `interactief`, `classificeren` (`klein`), 200,000 in / 50,000 out, at 09:59:00.

| Field | Value |
| --- | --- |
| `decision` | `local` |
| `executing_node` / `executing_participant` | `gem-shared` / `gemeenten` |
| `model` | `nl-klein-8b` |
| `routing_reason` | "**own node gem-shared** has 1 free GPU(s) for a klein model" |
| `rejected_nodes` | `[]` (network nodes are not evaluated when home has room) |
| `credits` | 0.2 × 0.012 + 0.05 × 0.04 = **0.0044** |

**Settlement:** none (own work at home). **Simulated:** the request, the gateway and the node.

### Step 1. No data class: refused (fail closed)

Input: `F1`, `ministerie`, no data class, `interactief`, `classificeren`, at 10:00:00.

| Field | Value |
| --- | --- |
| `decision` | `refused` |
| `executing_node` | `null` |
| `routing_reason` | "data class None is missing or unknown (**fail closed**)" |
| `rejected_nodes` | `[]` |
| `credits` | 0 |

**Settlement:** none. **Simulated:** the request and the gateway. The gateway sets the requesting org itself; gateway authentication (FSC) is described, not built.

### Step 2. `bijzonder` stays home and waits

Input: `B1`, `uitvoering`, `bijzonder`, `batch`, `analyse` (`groot`), 5,000,000 in / 500,000 out, at 10:00:30. Runs 20 min on `uvo-rc1`.

**First decision:** `wait` in the home queue of `uvo-rc1`. No other site is eligible:

| node | reason |
| --- | --- |
| `min-rc1` | "**bijzonder never leaves its owner**" |
| `prov-dc1` | "**bijzonder never leaves its owner**" |
| `gem-shared` | "**bijzonder never leaves its owner**" |
| `onderzoek-ai` | "**bijzonder never goes to an external provider**" |
| `eu-cloud` | "**bijzonder never goes to an external provider**" |

`min-rc1` belongs to the same legal person (`staat`) and is still rejected: the owner is the role, not the legal person.

**Final log line:** `local` at `uvo-rc1`, started **11:10:00**, `model` `nl-groot-moe`, `routing_reason` "no room in the network; waited in the home queue, then ran at home", the five rejected sites above, `credits` 5 × 0.12 + 0.5 × 0.26 = **0.73**. B1 does not start at 10:30: when the first GPU frees, 11 GPUs are still busy, and the twelfth is the kritiek reserve. It starts when the second GPU frees at 11:10.

**Settlement:** none (own work). **Simulated:** the request, the home queue and the seeded busy GPUs.

### Step 3. Home full: `intern` batch goes to `prov-dc1`

Input: `I1`, `uitvoering`, `intern`, `batch`, `samenvatten` (`middel`, above 8,000 input tokens), 20,000,000 in / 2,000,000 out, at 10:01:00. Runs 32 min on `uvo-rc1`, 40 min on `prov-dc1`.

At `prov-dc1`: admission = min(3 free − 1 reserve, 1 opened − 0 in use) = 1, so it can start at once and finish in 2,401 s (40 min + 1 s transfer). The home estimate is far later (all running and queued work ahead, spread over 11 usable GPUs), so the gain is above `min_gain_s` batch (600 s). The slot claim at `prov-dc1` says yes.

| Field | Value |
| --- | --- |
| `decision` | `federated` |
| `executing_node` / `executing_participant` | `prov-dc1` / `provincie` |
| `model` | `nl-middel-32b` |
| `routing_reason` | "**prov-dc1 finishes earliest** (2401 s); **gain** 10989.9 s **≥ min_gain batch** (600 s)" |
| `rejected_nodes` | `[("min-rc1", "no free capacity opened to the network"), ("gem-shared", "model class middel not hosted")]` |
| `credits` | 20 × 0.04 + 2 × 0.10 = **1.00** |

`onderzoek-ai` and `eu-cloud` are not checked, because a government node is eligible.

**Settlement:** both sides on the credit track: credits. `staat` −1.00, `provincie` +1.00. **Simulated:** both gateways, the cross-organisation call (M1), node status and token counts. The demo runs the router in one process; the same crossing over HTTP is in the README ("Run the gateways").

### Step 4. Displacement: freed home GPUs run `bijzonder`

Input: `B2`, `uitvoering`, `bijzonder`, `batch`, `analyse` (`groot`), 2,000,000 in / 200,000 out, at 10:20:00. Runs 8 min on `uvo-rc1`.

**First decision:** `wait` in the home queue, rejected sites as in step 2. The demo runs the same morning twice: with PeakPool, and with all work at home (`federation=False`).

| Time on `uvo-rc1` | With PeakPool (I1 ran at `prov-dc1`) | All work at home |
| --- | --- | --- |
| 10:21 | queue `[B1, B2]` | queue `[B1, I1, B2]` |
| 10:30 | a GPU frees; still 11 busy, the twelfth is the reserve | the same |
| 11:10 | B1 starts (until 11:30) | B1 starts (until 11:30) |
| 11:30 | **B2 starts** (until 11:38) | I1 starts (until 12:02) |
| 11:45 | | B2 starts (until 11:53) |

**Final log lines:** B1 and B2 `local` at `uvo-rc1`, started 11:10:00 and **11:30:00**, `credits` 0.73 and 2 × 0.12 + 0.2 × 0.26 = **0.292**. B2 starts **15 minutes earlier** than with all work at home, because I1 left the home queue.

**Settlement:** none (own work at home). **Simulated:** seeded job completions on `uvo-rc1`, the queue, token counts.

### Step 5. Tokens become credits, balances sum to 0

`settle()` on the log of steps 0 to 4.

| Output | Expected |
| --- | --- |
| `balances` | `staat` −1.00, `provincie` +1.00, `gemeenten` 0.00 |
| Staat sub-accounts | `uitvoering` −1.00, `ministerie` 0.00 (printed next to `staat`) |
| Sum of balances | **0.00** |
| `money_lines` | `[]` |
| `internal_lines` | `[]` |

Only I1 changes balances. F1 is refused, and L1, B1 and B2 are own work at home. **Simulated:** all token counts and the token table values.

### Step 6. Occupancy table

Printed at 10:05, from the same node status the router reads (`peakpool/occupancy.py`).

```
SIMULATED occupancy per node
node        owner       GPUs  in use     free  opened  guest           reserve window  queue
gem-shared  gemeenten   2     0 (0%)     2     0       0               closed          0
min-rc1     ministerie  6     6 (100%)   0     2       0 (0% of use)   closed          0
prov-dc1    provincie   4     2 (50%)    2     1       1 (50% of use)  closed          0
uvo-rc1     uitvoering  12    12 (100%)  0     3       0 (0% of use)   closed          1
```

Assertions: one row per government node, `uvo-rc1` queue = 1 (B1), `prov-dc1` runs 1 guest GPU (I1), and the first line contains `SIMULATED`. External providers are not network nodes and are not shown. **Simulated:** every number in the table.

## Optional steps (only after the core runs)

Not built yet. Their values are the original proposals, with the decision names of the code. Their times assume fixed durations in reference minutes; the built demo computes durations from the starter's model data, so the times will change when a step is built. <!-- TODO(review #6): build the optional steps, or drop them from the pitch. -->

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
| `decision` | `local` |
| `executing_node` | `uvo-rc1` |
| `model` | `nl-middel-32b` |
| `routing_reason` | "**kritiek stays home**: own model of class middel exists, capacity shortage is not an exception; waited, started 14:20" |
| `rejected_nodes` | `[]` (network nodes are not evaluated for kritiek) |
| `credits` | 0.5 × 0.04 + 0.1 × 0.10 = **0.03** |

**Settlement:** none (own work).

**Simulated:** the kritiek label (quota and audit are described, not built), reserve, queue.

### Step 7b. `kritiek` missing-model exception

This step applies the rule in [governance.md, Exception for a missing model](../governance.md#exception-for-a-missing-model): the Provincie (fictief) has no large model, so its kritiek analysis runs at `uvo-rc1`.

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
| `decision` | `federated` |
| `executing_node` / `executing_participant` | `uvo-rc1` / `staat` |
| `model` | `nl-groot-moe` |
| `routing_reason` | "**kritiek missing-model exception**: own node prov-dc1 has no model of class groot; host own kritiek queue empty; within 10% of host capacity (0 of 1 GPU used)" |
| `rejected_nodes` | `[("min-rc1", "model class groot not hosted"), ("gem-shared", "tier kritiek not accepted")]` |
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
| `decision` | `federated` |
| `executing_node` / `executing_participant` | `uvo-rc1` / `staat` |
| `model` | `nl-middel-32b` |
| `routing_reason` | "no free home GPU; **vertrouwelijk on dedicated MIG slice** at uvo-rc1, gain 40 min 4 s ≥ min_gain interactief" |
| `rejected_nodes` | `[("min-rc1", "vertrouwelijk needs a dedicated MIG slice or GPU: none free"), ("gem-shared", "data class vertrouwelijk not accepted")]` |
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
| `decision` | `federated` |
| `executing_node` / `executing_participant` | `uvo-rc1` / `staat` |
| `model` | `nl-groot-moe` |
| `routing_reason` | "**own node has no model of class groot**; earliest completion at uvo-rc1" |
| `rejected_nodes` | `[("min-rc1", "model class groot not hosted"), ("gem-shared", "model class groot not hosted")]` |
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
| `decision` | `federated` |
| `executing_node` / `executing_participant` | `min-rc1` / `staat` |
| `model` | `nl-middel-32b` |
| `routing_reason` | "no free home GPU; earliest completion at min-rc1 (16:30:01 vs 17:14:00 at home), gain 43 min 59 s ≥ min_gain batch" |
| `rejected_nodes` | `[("prov-dc1", "no free capacity opened to the network"), ("gem-shared", "model class middel not hosted")]` |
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
| `decision` | `federated` |
| `executing_node` / `executing_participant` | `prov-dc1` / `provincie` |
| `model` | `nl-klein-8b` |
| `routing_reason` | "no free home GPU; earliest completion at prov-dc1 (16:50:01 vs 18:20:00 at home), gain 89 min 59 s ≥ min_gain batch" |
| `rejected_nodes` | `[("min-rc1", "no free capacity opened to the network"), ("uvo-rc1", "no free capacity opened to the network")]` |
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

- **M1:** routing between `uitvoering` and `provincie` (step 3) and inside one organisation (steps 0 and 4). The demo runs the router in one process; the same crossing runs between simulated gateways over HTTP in the README demo. No real organisation is connected.
- **X4:** every log line has `simulated: true`; the occupancy table and the settlement printout start with `SIMULATED`. The README lists as described, not built: publishing slots in advance (the slot claim itself is a yes or no), signed hash-chained log, dedicated MIG slices, gateway authentication, emergency mode, year-end settlement run, high-risk log filter, leased node.

## Proposals to confirm

The docs leave these open. Each value is a proposal for the demo fixture and can change without changing any rule. Items 1, 3 to 10 and 14 are settled for the core steps by the built demo (see the shared fixture and the routing conventions); they stay open only for the optional steps.

1. Participant ids and tracks: `staat` (credit, sub-accounts `ministerie` and `uitvoering`), `provincie` (credit), `gemeenten` (money).
2. ondergrens of −100 credits in the fixture, as a stand-in for 10% of capacity opened per quarter.
3. Opened GPUs = floor(`gpus` × `max_external_share`) from the starter file, and the 10% kritiek cap rounded down to whole GPUs.
4. Dedicated MIG flags and processing agreements per site, kept in `rules/`.
5. Task type names and their size classes (replace with the starter's `task_models`).
6. `decision` values: `refused`, `wait`, `local`, `federated`, `external` (settled: the code's values).
7. One log line per request at its final outcome; none for a request still waiting at the end; the wait is `ts` minus the arrival (settled: no `queue_wait_s` field, it is not in governance.md's log fields).
8. Order of node checks, and the reason strings (tests match the bold key phrase).
9. `credits` filled for own work at home, ignored by `settle()`.
10. Simulated clock, seeded free times on `uvo-rc1`, durations in reference minutes.
11. The step 4 counterfactual is a printed comparison, not a second run.
12. Cost tariff of 3.00 EUR for `prov-dc1` in the step 11 fixture.
13. Optional steps start from their own node fixture but carry balances over.
14. Occupancy table column names, and only government nodes as rows.
15. Credit tolerance 1e-9 in tests.
