# PeakPool: context for AI assistants and new team members

This file tells an AI coding assistant (or a new person) what this submission is, what is already decided, and how to work in this folder. Read it first. It adds no rules of its own: the leading document is [governance.md](governance.md).

Team name: **PeakPool** (working name for the hackathon). Challenge: OneGov #3, Challenge 1 "Overheid Inferentie Netwerk" (government inference network), 9 and 10 December 2026, The Hague. The Dutch brief is leading.

## The project in five sentences

Government organisations each size their GPUs for their own peak, so one organisation waits while another has idle capacity. PeakPool is a federated network: each participant keeps its own gateway and nodes, routes its own requests, and lends spare capacity to the others under shared rules. Routing is decided by explicit, testable rules (data class first, fail closed), never by a prompt or a model. Use is metered in tokens, converted to credits (1 credit = 1 normalised H100 GPU-hour) and settled in credits or, where needed, in money at cost price. The legal vehicle is a convenant (agreement between public bodies) now, standard contracts under it, and a joint public body only if the network grows.

## Status

- The model is **frozen**. The legal and settlement model in [governance.md](governance.md) was declared final on 6 December 2026. Do not invent new rules, parameters or exceptions. Fix only clear errors, and flag anything that looks wrong instead of changing it.
- Code may be written now. The core demo must run end to end by **Wednesday 9 December, 18:00**. Demo freeze **Thursday 10 December, 11:00**. Team submission **by 13:00**; the hard deadline on Alkemio is **Thursday 10 December 2026, 14:00** (Amsterdam time).
- Everything is a simulation. No real requests, data, credentials or capacity figures go through the network.

## Who owns what

| Role | Owns | Edits |
| --- | --- | --- |
| Runtime owner | Everything that runs: nodes, gateways, routing, log writer, occupancy view, demo runner. Chooses own tools and plans own steps. | Anything outside the rules owner's folders |
| Rules owner | What the rules say, as config and as code (rule checks and settlement), expected demo results, docs, slides, pitch, submission | Only `rules/`, `peakpool/settlement/`, `peakpool/plugins/` and `docs/` in this folder |

This split keeps pull requests from colliding. The names behind the roles are on the project board.

## Working rules for Claude Code

Both team members work with an AI coding assistant, and both assistants read this file. The lane rules apply to the lane of the person you work for, so they never block the other owner.

**Know your lane.** At the start of a session, ask the human which role they have (rules owner or runtime owner) unless they already said it. Do not guess from the task.

**Rules owner lane.**

- Edit only `rules/`, `peakpool/plugins/`, `peakpool/settlement/`, `docs/` in this folder, and the tests for that code (suggested place: `tests/rules/`, `tests/plugins/`, `tests/settlement/`).
- If the task needs a change anywhere else, stop and describe the change for the runtime owner instead of making it.

**Runtime owner lane.** Everything that runs (nodes, gateways, routing, log writer, occupancy view, demo runner) and its tests. Do not edit the rules owner's folders; describe the change instead.

**Rules for both lanes.**

1. Never edit the starter's `tooling/` or the root `data/` (and, as above, not the root `docs/` or the starter's JSON schemas).
2. Tests first. Write the test from the expected result in [docs/demo-script.md](docs/demo-script.md) or [docs/process-logic.md](docs/process-logic.md), see it fail, then write the code.
3. Before a pull request, run all tests: ours and the starter's suite (56 tests at commit c81608d) from the repository root. Do not open a pull request while any test fails, and never skip or delete a test to make it pass.
4. Never add a rule, parameter or exception, and never change a number from [governance.md](governance.md) (legal doc v2), without asking a human first. Flag what looks wrong instead of fixing it.
5. Rule checks and settlement are deterministic Python. They never call a model, not even to explain a reason.
6. Names follow the runtime owner's code and types. If code and docs disagree on a name, the code wins and the docs are updated. Example: the participant id for ministerie plus uitvoering is `staat` (earlier drafts said `rijk`).
7. Paths, names and numbers in these docs are suggestions. If you change one while building, update this file and the doc in the same pull request.

## Where things live

```
submissions/peakpool/
  CLAUDE.md            this file
  governance.md        leading document: legal vehicle, rules, settlement, governance, lawyer questions
  docs/                working docs derived from governance.md (see docs/README.md)
  rules/               our rule config files, each with its own schema, loader and test
  peakpool/plugins/    rule checks: check(request, node, params) -> allow | deny | wait, reason
  peakpool/settlement/ credits_for, tariff script, settle()
```

The folders `rules/` and `peakpool/` may not exist yet. Create them when the first file lands.

**Never edit the starter's root `data/`, `docs/` or JSON schemas.** The starter's schemas are closed (`additionalProperties: false`), so any new field breaks its loader, its tests and CI. Our new rule files (tariff inputs, token table, plafond, ondergrens, reserve windows, pause thresholds) live in `rules/` with their own schema, loader and tests. Our copies of the starter's policy and network files use only starter fields and load with the starter's loader.

## Ground rules from the starter repository

1. Rules are explicit and testable. No decisions inside prompts. Rule checks never call a model.
2. Label the simulation. Every response, log line and screen says `simulated`, not only the README.
3. Fail closed. A request without a data class is refused with a reason.
4. Docs in English, identifiers in Dutch where the starter uses Dutch (`openbaar`, `kritiek`, `klein`, `uitvoering`).
5. One logical change per pull request. Update README, data and docs together.
6. Never commit credentials or API keys (for example the GreenPT key). Use environment variables.

## Naming rule (code of conduct)

- In data, config, tests, logs and the demo use only the starter's fictitious roles and ids: `ministerie`, `uitvoering`, `provincie`, `gemeenten`, written in prose as Ministerie (fictief), Uitvoeringsorganisatie (fictief), Provincie (fictief), Gemeentelijke samenwerking (fictief), Gemeente A/B (fictief).
- Real organisation names (Minbzk, Belastingdienst, Provincie Zuid-Holland, VNG) appear only when retelling the brief or describing the law. Never put a real name next to a simulated number, and never map a fictitious role to a real organisation.
- No verdicts on real organisations.

## The rules in short

Full text: [governance.md](governance.md). Build spec: [docs/process-logic.md](docs/process-logic.md).

1. **Routing at the requesting gateway**: data class (fail closed), model size class from task type, own capacity first, kritiek check, eligible network nodes, earliest expected completion above a minimum gain, slot confirmation, external provider last. Every decision is logged with destination, reason and rejected nodes.
2. **Bijzonder** (fiscal and special-category data) never leaves its owner. **Vertrouwelijk** only on a dedicated MIG slice or GPU. Relief for fiscal work comes from **displacement**: the owner's other work moves out, which frees its own GPUs.
3. **Kritiek** stays at home on the owner's reserve. It leaves only when the owner has no model of the needed class (missing-model exception, max 10% of host capacity, after the host's own kritiek, only for participants with own nodes) or in emergency mode. A capacity shortage is never a reason.
4. **Queue**: urgency class first, arrival order within a class. Settlement track and credit balance never change the order. No bidding, no price multipliers.
5. **Reserve lending**: batch only, inside reserve windows declared in advance, under the pause rule. No availability fee.
6. **Admission control at the receiving node** is the main protection against overload (the Braess warning in the brief).
7. **Metering**: tokens per model, one network-wide credit rate per model (token table, simulated), reviewed quarterly.
8. **Settlement**: credits when both sides are on the credit track and the requester stays above the ondergrens; otherwise money at the executor's cost tariff, invoiced monthly. Sum of all credit balances is always 0. Minbzk and Belastingdienst are one legal person (the Staat): their mutual work is internal, no balance change.
9. **Limits**: ondergrens 10% of capacity opened; plafond 5% of annual turnover, debt above it paid in money at year end. Both are parameters in config.
10. **Cost tariff**: one shared formula, inputs per participant, 60% utilisation norm, nobody sets a price by hand.

## What the demo must show (core, by Wednesday 18:00)

1. A request without a data class is refused with a reason (fail closed).
2. A bijzonder request stays home and waits in the home queue.
3. Home is full, so an intern batch job of `uitvoering` goes to `provincie`, and the log says why and which nodes were rejected.
4. The freed home slot runs the waiting bijzonder request (displacement).
5. The token count becomes credits, and the balances of all participants sum to zero.
6. One occupancy table shows every node, and every output says simulated.

Extras, in this order, only after the core runs: model for the task, receiver admission check, pause rule, one real Ollama call. Order of cuts when time runs short: calibration run, year-end settlement run, GreenPT real call (use a labelled mock), EIF slide, missing-model demo, pause rule demo. Never cut a core item.

## Described but not built

The README must list these as described, not built, and must never claim them: slot booking, signed hash-chained log, dedicated MIG slices, gateway authentication (FSC), emergency mode, year-end settlement run, high-risk (AI Act) log filter, leased node for fiscal work. Promising something that is not built is the highest submission risk (brief: "simulated connection shown as live").

## Open items

- Values of the task type to model class table are not filled yet (starter's `task_models` in `data/policy.yaml` is the base).
- Kritiek quota per participant: not set, parameter only.
- Seven lawyer questions can change code. Each has a config switch, so no answer blocks the build: [docs/lawyer-questions.md](docs/lawyer-questions.md).
- Starter facts in these docs come from reading starter commit c81608d (25 November 2026). Check them against the actual code in this fork before relying on them.

## Reading order

1. This file.
2. [docs/process-logic.md](docs/process-logic.md): what the code must do.
3. [docs/interface-contract.md](docs/interface-contract.md): log line and functions shared between runtime and rules code.
4. [docs/requirements.md](docs/requirements.md): brief requirements with priorities, deviations from the starter, build list.
5. [docs/team-plan.md](docs/team-plan.md): board cards and checkpoints.
6. [governance.md](governance.md) and [docs/decisions.md](docs/decisions.md) when you need the reason behind a rule.

## Licence

Code in this folder: Apache-2.0, like the starter. Rules, data and docs in this folder: CC BY 4.0. Material from the starter repository is credited to GovTechNL and contributors, with our changes marked.
