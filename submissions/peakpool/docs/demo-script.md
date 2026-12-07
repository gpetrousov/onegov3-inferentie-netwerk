# Demo script with expected results

This is the spec the demo and its tests are written against. Each step gives the input, the expected decision, the reason as the log prints it, and the credits or money line, so that every step can become a test assertion. It adds no rules: the rules come from [governance.md](../governance.md) and [process-logic.md](process-logic.md), which win if this file differs. Field names follow [interface-contract.md](interface-contract.md).

**Everything here is simulated.** All organisations are the starter's fictitious roles, all node ids, GPU counts, token counts, times and tariffs are invented test values, and no real request, data or capacity figure is used. Every log line has `simulated: true` and every screen and printout says `SIMULATED`.

Values that the docs leave open are marked **(proposal)** and collected in [Proposals to confirm](#proposals-to-confirm) at the end. The runtime owner may rename any of them; if so, update this file in the same pull request.

## Order

| Step | What it shows | Part | Brief requirement |
| --- | --- | --- | --- |
| 0 | A request runs at home at once (internal routing) | Core, warm-up | M1 (internal routing) |
| 1 | No data class: refused (fail closed) | Core | Ground rule 3, M2 |
| 2 | `bijzonder` stays home and waits in the home queue | Core | Fiscal data never leaves its column |
| 3 | Home full: an `intern` batch job of `uitvoering` goes to `provincie`, with reasons and rejected nodes | Core | M1 (external routing), M2, S1 |
| 4 | Displacement: the freed home slots run the waiting `bijzonder` work | Core | M1 (internal routing), fiscal relief |
| 5 | Tokens become credits; all balances sum to 0 | Core | M4, C2 |
| 6 | Occupancy table for every node, labelled simulated | Core | Occupancy question, X4 |
| 7 | `kritiek` stays home although another node is free | Optional | M4, kritiek rule |
| 8 | `vertrouwelijk` goes only to a node with a processing agreement and a free dedicated MIG slice | Optional | Data class table |
| 9 | Credits flow between two credit-track participants (the other direction) | Optional | M4 |
| 10 | Work inside one legal person: no balance change, sub-accounts only | Optional | M4, Staat rule |
| 11 | Money-track participant: money line at the executor's tariff, balances unchanged | Optional, extra | M4, two tracks |

Steps 0 to 6 run as one scenario on one simulated clock (the core fixture). Step 0 is a warm-up added in front so that the team plan numbers 1 to 6 stay the same. Steps 7 to 11 each start from their own small node fixture, so each can be tested alone. Credit balances carry over from step to step, so the final balance check in step 11 covers the whole run. **(proposal)**

## Shared fixture

### Participants (settlement parties)

| `participant` | Roles (`requesting_org` values) | Track | ondergrens in fixture |
| --- | --- | --- | --- |
| `staat` (fictief) | `ministerie`, `uitvoering` | `credit` | −100 credits |
| `provincie` | `provincie` | `credit` | −100 credits |
| `gemeenten` | `gemeenten` | `money` | not used (money track) |

`staat` is one fictitious legal person with two roles and two sub-accounts. It illustrates the governance rule that two roles of one legal person settle internally. It is not a real organisation and maps to none. **(proposal: participant ids, tracks, and −100 as a stand-in for "10% of capacity opened per quarter", far below any balance in this demo)**

All balances start at 0.00 credits.

### Nodes

| Node | Owner role | GPUs (H100, simulated) | Models (size classes) | Dedicated MIG slice for guests | Processing agreement with |
| --- | --- | --- | --- | --- | --- |
| `uitv-dc1` | `uitvoering` | 8 | `klein`, `middel`, `groot` | yes | `provincie` |
| `min-dc1` | `ministerie` | 4 | `klein`, `middel`, `groot` | no | `provincie` |
| `prov-dc1` | `provincie` | 4 | `klein`, `middel` | no | `ministerie`, `uitvoering` |
| `gem-dc1` | `gemeenten` | 2 | `klein` | no | none |

All nodes have the same security level. Reserve windows for all nodes: 22:00 to 06:00 and weekends, so they are closed in every step below (all steps run on a weekday between 10:00 and 17:00). No external provider and no research site take work in this demo: the starter's research site has no zero data retention, and an external provider is tried only when no eligible network node exists. **(proposal: node ids, GPU counts, models, MIG flags, agreements. Check the ids against the fork's network file; `prov-dc1` lacking `groot` matches the starter)**

MIG slices and processing agreements are config flags only. Slicing is described, not built.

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

`credits = tokens_in / 1,000,000 × input rate + tokens_out / 1,000,000 × output rate`. Tests compare credits with an absolute tolerance of 1e-9. **(proposal)**

### Routing conventions used for the assertions

- `decision` values: `refused`, `wait`, `run_home`, `run_network`, `external`. **(proposal; the runtime owner picks the final values)**
- One log line per request, written at its final outcome, as the contract says. A request that waits and then runs at home gets one `run_home` line whose `routing_reason` says it waited. The waiting itself is asserted on the home queue, which the occupancy table prints. **(proposal)**
- Node checks run in this order, and `rejected_nodes` gives the first check that fails for each node: data class (including processing agreement and dedicated slice for `vertrouwelijk`), security level, model class, free capacity opened to the network, reserve window. **(proposal)**
- `rejected_nodes` entries are `{"node": ..., "reason": ...}`. The reason strings below are proposals; tests should assert on the key phrase shown in bold.
- `credits` is filled for every executed request, also for own work at home (metering). `settle()` books nothing for work a role runs on its own node. **(proposal)**
- Expected completion = expected start + duration. Durations are fixture values, given per step.

## Core scenario (steps 0 to 6)

### Core fixture at 10:00 (simulated clock)

| Node | Busy GPUs | Free GPUs | Capacity opened to network | Guest work running | Home queue |
| --- | --- | --- | --- | --- | --- |
| `uitv-dc1` | 8 of 8, own work | 0 | 0 | 0 | empty |
| `min-dc1` | 4 of 4, own work | 0 | 1 | 0 | empty |
| `prov-dc1` | 1 of 4, own work | 3 | 2 | 0 | empty |
| `gem-dc1` | 0 of 2 | 2 | 1 | 0 | empty |

Seeded own jobs on `uitv-dc1` finish at **10:30, 11:10 and 11:45**, one GPU each; the other five GPUs stay busy past 12:30. The router knows these expected free times from the node status.

### Step 0. A request runs at home at once

| Input | Value |
| --- | --- |
| Time | 09:59:00 |
| Request id (fixture) | `L1` |
| `requesting_org` / `participant` | `gemeenten` / `gemeenten` |
| `data_class` / `urgency` | `openbaar` / `interactief` |
| `task_type` / `size_class` | `classificeren` / `klein` |
| Tokens | 200,000 in, 50,000 out |
| Duration (fixture) | 30 s, so it ends at 09:59:30, before the 10:00 fixture |

**Expected log line**

| Field | Value |
| --- | --- |
| `decision` | `run_home` |
| `executing_node` / `executing_participant` | `gem-dc1` / `gemeenten` |
| `model_reason` | "task table: classificeren → klein" |
| `routing_reason` | "**free home GPU**: own capacity first" |
| `rejected_nodes` | `[]` (network nodes are not evaluated when home has room) |
| `executed_share` | 1.0 |
| `credits` | 0.2 × 0.012 + 0.05 × 0.04 = **0.0044** |

**Settlement:** none (own work at home). Balances unchanged.

**Simulated:** the request, the gateway and the node.

### Step 1. No data class: refused (fail closed)

| Input | Value |
| --- | --- |
| Time | 10:00:00 |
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
| Request id (fixture) | `B1` |
| `requesting_org` / `participant` | `uitvoering` / `staat` |
| `data_class` | `bijzonder` |
| `urgency` | `batch` |
| `task_type` / `size_class` | `analyse` / `groot` |
| Tokens | 5,000,000 in, 500,000 out |
| Duration (fixture) | 40 min |

**Expected decision:** wait in the home queue of `uitv-dc1`, position 1. No network node is eligible, and no external provider is tried.

Assertion at 10:01: home queue of `uitv-dc1` = `[B1]`.

`rejected_nodes` for B1 (printed in its final line, step 4):

| node | reason |
| --- | --- |
| `min-dc1` | "**bijzonder never leaves its owner**" |
| `prov-dc1` | "**bijzonder never leaves its owner**" |
| `gem-dc1` | "**bijzonder never leaves its owner**" |

Note: `min-dc1` belongs to the same legal person (`staat`) and is still rejected. The owner is the role, not the legal person.

**Settlement:** none (own work).

**Simulated:** the request, the queue and the seeded busy GPUs.

### Step 3. Home full: `intern` batch goes to `provincie`

| Input | Value |
| --- | --- |
| Time | 10:01:00 |
| Request id (fixture) | `I1` |
| `requesting_org` / `participant` | `uitvoering` / `staat` |
| `data_class` | `intern` |
| `urgency` | `batch` |
| `task_type` / `size_class` | `samenvatten` / `middel` |
| Tokens | 20,000,000 in, 2,000,000 out |
| Duration (fixture) | 50 min on any node |

**Expected completion**

| Option | Expected start | Expected completion |
| --- | --- | --- |
| Home `uitv-dc1` | 11:10 (10:30 goes to B1, which is ahead in the batch queue) | 12:00 |
| `prov-dc1` | 10:01 | 10:51 |

Gain 69 min, above the batch minimum gain of 10 min, so the request moves.

**Expected log line**

| Field | Value |
| --- | --- |
| `decision` | `run_network` |
| `executing_node` / `executing_participant` | `prov-dc1` / `provincie` |
| `model_reason` | "task table: samenvatten → middel" |
| `routing_reason` | "**no free home GPU**; earliest completion at prov-dc1 (10:51 vs 12:00 at home), **gain 69 min ≥ 10 min**" |
| `rejected_nodes` | `[{"node": "min-dc1", "reason": "no free capacity opened to the network"}, {"node": "gem-dc1", "reason": "model class middel not hosted"}]` |
| `tokens_in` / `tokens_out` | 20,000,000 / 2,000,000 |
| `executed_share` | 1.0 |
| `credits` | 20 × 0.04 + 2 × 0.10 = **1.00** |

**Settlement:** both sides on the credit track, requester stays above its ondergrens: credits. `staat` −1.00, `provincie` +1.00.

**Simulated:** both gateways, the cross-organisation call (M1), node status, token counts. Slot confirmation is described, not built: in the demo, admission is the check "free capacity opened to the network" at the receiving node.

### Step 4. Displacement: freed home slots run `bijzonder`

A second `bijzonder` request arrives while B1 waits.

| Input | Value |
| --- | --- |
| Time | 10:20:00 |
| Request id (fixture) | `B2` |
| `requesting_org` / `participant` | `uitvoering` / `staat` |
| `data_class` / `urgency` | `bijzonder` / `batch` |
| `task_type` / `size_class` | `analyse` / `groot` |
| Tokens | 2,000,000 in, 200,000 out |

**Expected outcome**

| Event | With PeakPool rules | Counterfactual: I1 stayed home |
| --- | --- | --- |
| Home queue at 10:21 | `[B1, B2]` | `[B1, I1, B2]` |
| GPU free at 10:30 | B1 starts | B1 starts |
| GPU free at 11:10 | **B2 starts** | I1 starts |
| GPU free at 11:45 | free for other own work | B2 starts |

B2 starts 35 minutes earlier because I1 left. The counterfactual is printed as a comparison line, not run. **(proposal)**

**Expected log lines** (written when each request completes)

| Field | B1 | B2 |
| --- | --- | --- |
| `decision` | `run_home` | `run_home` |
| `executing_node` / `executing_participant` | `uitv-dc1` / `staat` | `uitv-dc1` / `staat` |
| `routing_reason` | "**bijzonder never leaves its owner**; waited in home queue, started 10:30" | "**bijzonder never leaves its owner**; waited in home queue, started 11:10" |
| `rejected_nodes` | as in step 2 | same three nodes, same reason |
| `credits` | 5 × 0.12 + 0.5 × 0.26 = **0.73** | 2 × 0.12 + 0.2 × 0.26 = **0.292** |

**Settlement:** none (own work at home). Balances unchanged.

**Simulated:** seeded job completions on `uitv-dc1`, queue, token counts.

### Step 5. Tokens become credits, balances sum to 0

Run `settle()` on the log of steps 0 to 4.

| Output | Expected |
| --- | --- |
| `balances` | `staat` −1.00, `provincie` +1.00, `gemeenten` 0.00 |
| Sum of balances | **0.00** |
| `money_lines` | `[]` |
| `internal_lines` | `[]` |

Only I1 changes balances. Step 1 is refused, and L1, B1 and B2 are own work at home.

**Simulated:** all token counts and the token table values (benchmark × 3, our estimate).

### Step 6. Occupancy table

Printed at 10:05, from the same node status the router reads.

```
SIMULATED: occupancy at 10:05 (no real capacity figures)
node      participant  gpus  busy  free  opened  guest_in_use  reserve_window  queue
uitv-dc1  staat        8     8     0     0       0             closed          1
min-dc1   staat        4     4     0     1       0             closed          0
prov-dc1  provincie    4     2     2     2       1             closed          0
gem-dc1   gemeenten    2     0     2     1       0             closed          0
```

Assertions: one row per node, `uitv-dc1` queue = 1 (B1), `prov-dc1` busy = 2 (own job + I1), and the first line contains `SIMULATED`. **(proposal: column names)**

**Simulated:** every number in the table. Shown as a table, not a live map.

## Optional steps (only after the core runs)

### Step 7. `kritiek` stays home

Fixture at 14:00: `uitv-dc1` 8 of 8 busy, including its kritiek reserve GPU, which runs an earlier own kritiek job until 14:20. `min-dc1` has 1 free GPU opened to the network and hosts `groot`.

| Input | Value |
| --- | --- |
| Request id | `K1` |
| `requesting_org` / `participant` | `uitvoering` / `staat` |
| `data_class` / `urgency` | `intern` / `kritiek` |
| `task_type` / `size_class` | `analyse` / `groot` |
| Tokens | 500,000 in, 100,000 out |

**Expected decision:** wait at home, position 1 in the home queue (kritiek goes before any waiting batch). Starts 14:20 on `uitv-dc1`. The free GPU at `min-dc1` is not used.

| Field | Value |
| --- | --- |
| `decision` | `run_home` |
| `executing_node` | `uitv-dc1` |
| `routing_reason` | "**kritiek stays home**: own model of class groot exists, capacity shortage is not an exception; waited, started 14:20" |
| `rejected_nodes` | `[]` (network nodes are not evaluated for kritiek) |
| `credits` | 0.5 × 0.12 + 0.1 × 0.26 = **0.086** |

**Settlement:** none (own work). The missing-model exception is not shown here; it is a separate extra.

**Simulated:** the kritiek label (quota and audit are described, not built), reserve, queue.

### Step 8. `vertrouwelijk` only with a processing agreement and a dedicated slice

Fixture at 15:00: `prov-dc1` 4 of 4 busy, first free GPU 15:40. `uitv-dc1` has 1 free dedicated MIG slice opened to the network. `min-dc1` has free capacity but no dedicated slice. `gem-dc1` is free.

| Input | Value |
| --- | --- |
| Request id | `V1` |
| `requesting_org` / `participant` | `provincie` / `provincie` |
| `data_class` / `urgency` | `vertrouwelijk` / `interactief` |
| `task_type` / `size_class` | `samenvatten` / `middel` |
| Tokens | 1,000,000 in, 200,000 out |
| Duration (fixture) | 20 s |

Expected completion: home 15:40:20, `uitv-dc1` 15:00:20. Gain 40 min, above the interactief minimum gain of 2 s.

| Field | Value |
| --- | --- |
| `decision` | `run_network` |
| `executing_node` / `executing_participant` | `uitv-dc1` / `staat` |
| `routing_reason` | "no free home GPU; **vertrouwelijk on dedicated MIG slice** at uitv-dc1, gain 40 min ≥ 2 s" |
| `rejected_nodes` | `[{"node": "min-dc1", "reason": "vertrouwelijk needs a dedicated MIG slice or GPU: none free"}, {"node": "gem-dc1", "reason": "vertrouwelijk: no processing agreement with provincie"}]` |
| `credits` | 1 × 0.04 + 0.2 × 0.10 = **0.06** |

**Settlement:** credits. `provincie` −0.06, `staat` +0.06. Running balances: `staat` −0.94, `provincie` +0.94.

**Simulated:** the MIG slice and the processing agreement are config flags; slicing is described, not built.

### Step 9. Credits between two credit-track participants

This uses the worked example from the token table. Fixture at 15:30: `min-dc1` has 1 free GPU opened to the network; `uitv-dc1` has none free; `prov-dc1` does not host `groot`.

| Input | Value |
| --- | --- |
| Request id | `C1` |
| `requesting_org` / `participant` | `provincie` / `provincie` |
| `data_class` / `urgency` | `openbaar` / `batch` |
| `task_type` / `size_class` | `analyse` / `groot` |
| Tokens | 20,000,000 in, 2,000,000 out |

| Field | Value |
| --- | --- |
| `decision` | `run_network` |
| `executing_node` / `executing_participant` | `min-dc1` / `staat` |
| `routing_reason` | "**own node has no model of class groot**; earliest completion at min-dc1" |
| `rejected_nodes` | `[{"node": "uitv-dc1", "reason": "no free capacity opened to the network"}, {"node": "gem-dc1", "reason": "model class groot not hosted"}]` |
| `credits` | 20 × 0.12 + 2 × 0.26 = **2.92** |

This is batch work, so it is ordinary routing, not the kritiek missing-model exception.

**Settlement:** credits. `provincie` −2.92, `staat` +2.92. Running balances: `staat` +1.98, `provincie` −1.98, sum 0.00. Both stay above −100.

**Simulated:** token counts, node status.

### Step 10. Inside one legal person: no balance change

Fixture at 16:00: `uitv-dc1` 8 of 8 busy until 16:50; `min-dc1` has 1 free GPU opened; `prov-dc1` has none free.

| Input | Value |
| --- | --- |
| Request id | `S1` |
| `requesting_org` / `participant` | `uitvoering` / `staat` |
| `data_class` / `urgency` | `intern` / `batch` |
| `task_type` / `size_class` | `samenvatten` / `middel` |
| Tokens | 4,000,000 in, 400,000 out |
| Duration (fixture) | 30 min |

Expected completion: home 17:20, `min-dc1` 16:30. Gain 50 min.

| Field | Value |
| --- | --- |
| `decision` | `run_network` |
| `executing_node` / `executing_participant` | `min-dc1` / `staat` |
| `routing_reason` | "no free home GPU; earliest completion at min-dc1 (16:30 vs 17:20 at home), gain 50 min ≥ 10 min" |
| `rejected_nodes` | `[{"node": "prov-dc1", "reason": "no free capacity opened to the network"}, {"node": "gem-dc1", "reason": "model class middel not hosted"}]` |
| `credits` | 4 × 0.04 + 0.4 × 0.10 = **0.20** |

**Settlement:** internal. Balances unchanged (`staat` stays +1.98). One `internal_lines` entry: sub-account `uitvoering` −0.20, sub-account `ministerie` +0.20, management information only, no money.

**Simulated:** the legal person `staat` and its sub-accounts.

### Step 11. Money track (extra)

Fixture at 16:30: `gem-dc1` 2 of 2 busy until 18:00; `prov-dc1` has 1 free GPU opened; `min-dc1` and `uitv-dc1` have none free. Cost tariff of `prov-dc1` in the fixture: 3.00 EUR per normalised GPU-hour, simulated. **(proposal; in the real run the value comes from `compute_tariffs`)**

| Input | Value |
| --- | --- |
| Request id | `G1` |
| `requesting_org` / `participant` | `gemeenten` / `gemeenten` (money track) |
| `data_class` / `urgency` | `openbaar` / `batch` |
| `task_type` / `size_class` | `classificeren` / `klein` |
| Tokens | 10,000,000 in, 1,000,000 out |

| Field | Value |
| --- | --- |
| `decision` | `run_network` |
| `executing_node` / `executing_participant` | `prov-dc1` / `provincie` |
| `routing_reason` | "no free home GPU; earliest completion at prov-dc1, gain above 10 min" |
| `rejected_nodes` | `[{"node": "min-dc1", "reason": "no free capacity opened to the network"}, {"node": "uitv-dc1", "reason": "no free capacity opened to the network"}]` |
| `credits` | 10 × 0.012 + 1 × 0.04 = **0.16** |

**Settlement:** money, because one side is on the money track. One `money_lines` entry: payer `gemeenten`, payee `provincie`, 0.16 credits × 3.00 EUR = **0.48 EUR**, on the monthly invoice. Balances unchanged.

**Simulated:** the tariff, the invoice (no money moves), token counts.

## Final settlement check (whole run)

`settle()` on the log of steps 0 to 11:

| Output | Expected |
| --- | --- |
| `balances` | `staat` +1.98, `provincie` −1.98, `gemeenten` 0.00 |
| Sum | **0.00** |
| `internal_lines` | 1 (step 10) |
| `money_lines` | 1 (step 11), 0.48 EUR |

If only steps 0 to 6 run, the check in step 5 applies instead.

## What is simulated, per brief item

- **M1:** routing between `uitvoering` and `provincie` (step 3) and inside one organisation (steps 0 and 4) runs between simulated gateways on one machine. No real organisation is connected.
- **X4:** every log line has `simulated: true`; the occupancy table and the settlement printout start with `SIMULATED`. The README lists as described, not built: slot booking, signed hash-chained log, dedicated MIG slices, gateway authentication, emergency mode, year-end settlement run, high-risk log filter, leased node.

## Proposals to confirm

The docs leave these open. Each value above is a proposal for the demo fixture and can change without changing any rule.

1. Participant ids and tracks: `staat` (credit, roles `ministerie` and `uitvoering`), `provincie` (credit), `gemeenten` (money).
2. ondergrens of −100 credits in the fixture, as a stand-in for 10% of capacity opened per quarter.
3. Node ids, GPU counts, models per node, dedicated MIG flags and processing agreements.
4. Task type names and their size classes (replace with the starter's `task_models`).
5. `decision` values: `refused`, `wait`, `run_home`, `run_network`, `external`.
6. One log line per request at its final outcome; waiting is asserted on the home queue.
7. Order of node checks, and the reason strings (tests match the bold key phrase).
8. `credits` filled for own work at home, ignored by `settle()`.
9. Simulated clock, seeded free times on `uitv-dc1` and job durations.
10. The step 4 counterfactual is a printed comparison, not a second run.
11. Cost tariff of 3.00 EUR for `prov-dc1` in the step 11 fixture.
12. Optional steps start from their own node fixture but carry balances over.
13. Occupancy table column names.
14. Credit tolerance 1e-9 in tests.
