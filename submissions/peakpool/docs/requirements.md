# Challenge requirements, priorities and fit with the starter

All five Must items are covered by design. Routing (M1, M2) and the core of allocation and settlement (M4) must run in the demo; the rest can be text. Starter facts come from reading starter commit c81608d (25 November 2026): check them against the code in this fork.

Priority means: **Critical** = the submission is invalid or the demo fails without it; **Desirable** = earns points, build if the core runs; **Text only** = no code, a README or slide is enough; **Drop first** = cut when time runs short.

## Requirements by priority

| Level in brief | Requirement | Our answer | Priority | Status |
| --- | --- | --- | --- | --- |
| Must | M1. Federated routing, internal and external, between at least 2 of the 4 roles; simulated parts labelled | Starter gateways. One request stays home, one goes from Uitvoeringsorganisatie (fictief) to Provincie (fictief). Every response and screen says simulated | Critical | Demo |
| Must | M2. Routing criteria and the data needed from consumer and provider | The flow in [process-logic.md](process-logic.md); reason and rejected nodes in each log line | Critical | Demo; slot booking and gateway authentication described |
| Must | M3. Named legal or administrative vehicle and why | Convenant now, standard contracts under it, gemeenschappelijke regeling later ([governance.md](../governance.md)) | Critical, text only | Described |
| Must | M4. Explicit allocation and settlement for both sides (a worked-out design is enough) | One queue for all, kritiek at home, tokens to credits with sum 0, money at the executor's cost tariff, ondergrens and plafond | Critical: queue and tokens to credits run. Desirable: tariff script, ondergrens and plafond in code. Text only: year-end rule | Queue, token table in demo; rest per priority |
| Must | M5. Open source and a readable explanation | Apache-2.0 code, CC BY 4.0 rules and docs, credit to GovTechNL; README of 1 to 2 pages; one command runs the demo | Critical | Planned |
| Should | S1. Routing configurable and auditable: why did request X go to location Y | Reason log from the starter's explainable router; thresholds in config | Desirable, cheap | Reason log in demo; signed hash chain described |
| Should | S2. Governance sketch: who decides, escalation path | Network council, operations team, escalation up to OBDO, emergency mode | Desirable, text only | Described |
| Should | S3. Simple, robust, decentralised rollout | New participant = one node config file; a silent node drops out | Desirable | Config file in demo if time, otherwise text |
| Should not | X1. Pretending the legal framework exists | Every position labelled a hypothesis; lawyer questions | Check before submit | Low risk |
| Should not | X2. Pure tech demo or pure policy paper | Rules as code plus legal document | Critical: something must run | Medium risk if code is late |
| Should not | X3. Allocation left implicit | Queue rule written and tested | Critical, same as M4 | Low risk |
| Should not | X4. Simulated connection shown as live | Simulated label everywhere; README lists what is not built | Critical, same as M1 | High risk: README must not promise signing or keys |
| Could | C1. Alignment with the EIF layers | Existing parts mapped to the four layers (governance.md) | Drop first; one slide | Text ready |
| Could | C2. Settlement model including token usage | Token table as config | Desirable, almost free with M4 | Demo |
| Could | C3. Scaling beyond the four organisations | Same templates; municipalities without GPUs join through a shared body | Text only | Described; technical scaling of status polling is a gap |
| Deliverable | Working prototype with simulated parts labelled | See M1, M2, M4 | Critical | Planned |
| Deliverable | Routing, prioritisation and settlement rules as readable config or code | `submissions/peakpool/rules/` | Critical | Planned |
| Deliverable | Short explanation of approach, assumptions, limitations and legal vehicle | README plus governance.md | Critical | Planned |
| Deliverable | Source code open source on GitHub | Public fork | Critical | Planned |
| Deliverable | Pitch of max 3 minutes and max 10 slides | Pitch focus in governance.md | Critical | Not started |
| Deliverable | Submission on Alkemio with link to code | Before Thursday 10 December 2026, 14:00 | Critical | Not started |
| Tech partner | GreenPT API: real call on free hackathon credits | Real call, contract and 5 data conditions assumed and labelled | Drop first; use a labelled mock | Optional |

## Brief questions beyond Must

The jury scores fit with the challenge, so these matter even though they are not graded as Must.

| Brief question | What we show | Priority |
| --- | --- | --- |
| Fiscal data never leaves its column | Bijzonder stays home; displacement frees the home GPU for it | Critical (core demo) |
| Occupancy per location, like grid congestion | One occupancy table per node (free capacity, capacity opened, reserve window open, queue length), read from the same status the router uses | Critical (core demo) |
| Who goes first when capacity is short | Queue rule (M4) and kritiek at home | Critical, same as M4 |
| Impact versus the starter | Impact number from the starter's peak scenario, shown whatever it is | Desirable, strong for the pitch |
| Model per task | Task type to model class with reason in log | Desirable |
| Reserve lending | Batch booked into an open reserve window; simple pause rule | Desirable |
| Kritiek without the right model | Missing-model exception, Provincie (fictief) to Uitvoeringsorganisatie (fictief) | Drop first if short; text exists |
| Braess warning | Hybrid: admission at the receiving node is the main protection, plus slot confirmation, a small minimum gain and pause statistics | Admission and minimum gain in demo, slots described |
| Optimal mix inside and outside government | Own capacity, then network, then external provider last, only openbaar and intern, under own procurement | Labelled mock if time runs out |

**Order of cuts when time runs short:** calibration run, year-end settlement run, GreenPT real call (use a labelled mock), EIF slide, missing-model demo, pause rule demo. Never cut a Critical row.

## Where we deviate from the starter

| Starter behaviour | Our rule | What to do |
| --- | --- | --- |
| Solidarity reserve: kritiek may use 10% of a busy site's reserve for any shortage | Kritiek leaves home only for a missing model class, max 10% of host, after host's own kritiek | Router: replace the shortage trigger with a missing-model check; the starter's solidarity test stays in the starter, our test in our folder |
| `price_multiplier` kritiek 1.5, batch 0.6 | No surcharge or discount | Set all multipliers to 1.0 in our config |
| Batch routed to the cheapest site | Batch routed by earliest completion; price only as a max-price filter | Batch objective = time |
| Output tokens cost 10x input, unnamed reference GPU | Benchmarks: 2 to 3x; reference GPU = H100 | Our token table for credits and money; keep starter GPU-seconds for simulator load so the impact number stays comparable |
| `settlement.py` uses actual site GPU-hours, euros only, fixed self-declared tariffs | Normalised credits, two tracks, cost formula, ondergrens, plafond | New settlement module in our folder |
| Research site checked like an internal site | Research site is external: 5 data conditions | It has no zero data retention, so it gets no work |
| Market mock with bids | No bidding | Do not show it in the demo |
| Log in memory, unsigned | Signed, hash-chained log | Described, not built; add token counts and reason to each log line |
| Closed JSON schemas (`additionalProperties: false`) | Our new fields cannot go into starter files | Our rule files in `submissions/peakpool/rules/` with own schema, loader and tests; root `data/` and `docs/` unchanged so CI stays green |
| Fail closed = header present only | Same rule, plus requesting org set by the gateway | Keep; gateway authentication described (FSC) |

## Build list

| What | Starter file | Keep or change |
| --- | --- | --- |
| Internal and external gateway, fail closed | `tooling/inferentienet/gateway.py` | Keep; add actual token counts to each log line |
| Explainable router | `tooling/inferentienet/router.py` | Add missing-model exception and reserve window check; batch by time |
| Queue: urgency, then arrival | `tooling/inferentienet/simulate.py` | Keep, already matches |
| Day simulator and scenarios | `simulate.py`, `data/scenarios.yaml` | Add our rules as a separate mode; keep naive and coordinated for comparison |
| Settlement | `tooling/inferentienet/settlement.py` | Multipliers 1.0; credits from our token table (tokens × credit rate per model, 1 credit = 1 H100-hour), not from site GPU-hours; money at executor's tariff; tracks, ondergrens, plafond |
| Task type to model class | `data/policy.yaml`, `task_models` | Keep; describe in README |
| Node status | `GET /federation/v1/status` | Add capacity opened and reserve window state; feeds the occupancy table |

New files in `submissions/peakpool/rules/`, each with its own schema, loader and test: tariff inputs and the cost formula script, token table, ondergrens and plafond, reserve windows, pause thresholds.

## Prototype scope (from governance.md)

- [ ] Tariff config with simulated inputs per fictitious role, and a script that computes each cost tariff
- [ ] Queue rule: urgency class first, arrival order, track and balance ignored
- [ ] Token conversion table as configuration
- [ ] ondergrens and plafond as parameters
- [ ] Simple pause rule on a lent reserve, guest billed only for executed work
- [ ] Task type to model class, reason in the log
- [ ] Occupancy table per node, and one batch request booked into an open reserve window
- [ ] Relief for bijzonder: intern work moves out, freed home GPU runs the waiting bijzonder request
- [ ] Impact number from the starter's peak scenario: share of own kritiek and interactief work at Uitvoeringsorganisatie (fictief) within its norm, 35% naive and 7% coordinated in the starter (simulated), ours shown whatever it is
- [ ] Missing-model exception: kritiek analysis of Provincie (fictief), which has no large model, runs at Uitvoeringsorganisatie (fictief) within 10% of its capacity

Described but not built, and listed so in the README: slot booking, signed hash-chained log, dedicated MIG slices, gateway authentication, emergency mode, year-end settlement run, high-risk log filter.

## Top risks

1. **The impact number may not beat 35%.** The reserve is lent mostly at night, while the peak is in the day. Run it early and show it whatever it is, with the explanation ready.
2. **Much described, little built.** If code is late we look like a policy paper (X2), and the README must not promise signing or keys we did not build (X4).
3. **Two price rules** (one network rate in credits, the executor's tariff in money) are hard to explain in 3 minutes. Lead with one price for the user.
4. **Hour-for-hour exchange may count as payment** for VAT and the Wet markt en overheid. The fallback is described and is one config switch (Q1).
5. **External capacity only as the last step** may read as ignoring the brief's optimal mix. Say that the mix is set by rules: own, network, external.
