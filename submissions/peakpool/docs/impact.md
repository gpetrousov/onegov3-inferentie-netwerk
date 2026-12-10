# Impact: the problem in numbers (starter simulator)

**SIMULATED.** All numbers come from the starter repository's simulator with its own demand file. The baseline section uses the starter's own routing rules; the last section adds PeakPool's rules. Every organisation is a fictitious role from the starter.

## What we ran

From the repository root, after `pip install -e tooling`:

```bash
cd tooling
python -m inferentienet.simulate --scenario piek-uitvoering --compare
python -m inferentienet.simulate --scenario drukke-dag --compare
```

Starter version: our fork's main at commit 0dd0f55 (8 Dec 2026). The output is deterministic (seeded demand file), so the same commands give the same numbers.

- `piek-uitvoering`: 2.5 times the interactive demand at the Uitvoeringsorganisatie (fictief) between 08:00 and 20:00. Half of that demand is `bijzonder` and may not leave its owner (scenario text in `data/scenarios.yaml`).
- `drukke-dag`: the same peak, plus an enforcement action at the province and grid congestion in the evening.
- `naive`: every request takes the fastest route. `coordinated`: the starter's coordination rules, which protect each receiving site's own users.

## Result: coordination protects the receivers and hurts the organisation with the peak

Own users (kritiek + interactief) served within their norm, per site:

| Site (owner, fictitious) | piek-uitvoering naive | piek-uitvoering coordinated | drukke-dag naive | drukke-dag coordinated |
|---|---|---|---|---|
| min-rc1 (Ministerie) | 98% | 100% | 90% | 100% |
| **uvo-rc1 (Uitvoeringsorganisatie)** | **35%** | **7%** | **17%** | **7%** |
| prov-dc1 (Provincie) | 97% | 100% | 91% | 100% |
| gem-shared (Gemeentelijke samenwerking) | 100% | 100% | 100% | 100% |

Other numbers from the same runs (piek-uitvoering, naive → coordinated):

- Interactive work of the Uitvoeringsorganisatie within norm: 40% → 26%; mean delay 266 s → 5,301 s.
- Work run elsewhere: 49% → 23% of all work.
- Paid to research and commercial sites: EUR 239 → EUR 143 (simulated prices).

**The headline:** with the starter's coordination, the three organisations without a peak get to 100%, and the one organisation that has the peak drops from 35% to 7% of its own users served on time. Coordination that only protects receivers moves the problem to the organisation that needed help.

## PeakPool's displacement rule, measured in the same simulator

`peakpool/impact.py` runs the starter simulator unchanged, with PeakPool's rules added to the starter's coordinated router:

- **Displacement** (process-logic.md; governance.md, routing steps 4 and 5). Time-sensitive `intern` and `openbaar` work (not `kritiek`) moves to the open site with the earliest expected completion, if that finishes at least the minimum gain (`min_gain_s`) sooner than at home. Receivers keep the starter's protection.
  This is a second copy of the rule, on the starter's router, so that the numbers stay comparable with the starter's runs. It decides when a request arrives, because the starter simulator has no home queue. Our own router (`peakpool/router/route.py`) also takes queued `intern` and `openbaar` work back out of the home queue when the network has room.
- **Vertrouwelijk rule** (governance.md, point 10). `vertrouwelijk` work runs at another organisation only on a node with a dedicated slice and a processing agreement with the requester (`rules/nodes.yaml`). Otherwise it waits.

```bash
cd submissions/peakpool
python -m peakpool.impact --scenario piek-uitvoering
python -m peakpool.impact --scenario drukke-dag
```

| Metric (SIMULATED) | starter naive | starter coordinated | + displacement | + vertrouwelijk rule |
|---|---|---|---|---|
| piek-uitvoering: uvo-rc1 own users within norm | 35% | 7% | 10% | 7% |
| piek-uitvoering: Uitvoeringsorganisatie interactive work within norm | 40% | 26% | 29% | 25% |
| piek-uitvoering: all work within norm | 60% | 52% | 53% | 50% |
| drukke-dag: uvo-rc1 own users within norm | 17% | 7% | 10% | 7% |
| drukke-dag: Uitvoeringsorganisatie interactive work within norm | 31% | 26% | 29% | 25% |
| Work never finished (chunks) | 0 | 0 | 0 | 156 |

**Result: displacement gives a small gain (7% to 10%), and our own vertrouwelijk rule takes it away again.** PeakPool does not solve this peak.

Why, from the same runs:

1. **The work that may not leave is larger than the node.** In the peak hours, the Uitvoeringsorganisatie's interactive `bijzonder` work alone needs 63% to 99% of uvo-rc1's capacity in a slot at the hours we checked (for example 13,306 of 13,500 reference GPU-seconds at 10:00). No routing rule can fix that, because this work may only run at home.
2. **The starter already moves the `intern` work out.** In coordinated mode, about 56 of 59 reference GPU-hours of its interactive `intern` work already runs elsewhere. Displacement has little left to move.
3. **The rest is `vertrouwelijk`, and our rule keeps it home.** About 82 reference GPU-hours of interactive `vertrouwelijk` work stays at uvo-rc1, because no other node has a dedicated slice.
4. **A gap in our own config.** With the vertrouwelijk rule, 156 interactive chunks of the Gemeentelijke samenwerking (fictief) never run: they need a middel model that gem-shared does not host, and no node has a processing agreement with gemeenten. The percentages above do not count unfinished work, so gemeenten's 100% in that column hides this.

What follows for the design: for a peak of work that may not leave, the lever is capacity under the owner's own control (more own GPUs, or a node leased to it under lawyer question 8, switch `leased_nodes_allowed`), not routing. Routing and displacement help the organisations whose peak is shareable work.
