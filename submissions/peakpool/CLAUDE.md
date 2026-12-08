# PeakPool: context for AI assistants and new team members

This file tells an AI coding assistant (or a new person) what this submission is and how to work in this folder. Read it first. It adds no rules of its own: the leading document is [governance.md](governance.md).

Team name: **PeakPool**. Challenge: OneGov #3, Challenge 1 "Overheid Inferentie Netwerk" (government inference network), 9 and 10 December 2026, The Hague. The Dutch brief is leading.

## The project in five sentences

Government organisations each size their GPUs for their own peak, so one organisation waits while another has idle capacity. PeakPool is a federated network: each participant keeps its own gateway and nodes, routes its own requests, and lends spare capacity to the others under shared rules. Routing is decided by explicit, testable rules (data class first, fail closed), never by a prompt or a model. Use is metered in tokens and converted to credits, where 1 credit = 1 reference GPU-hour (speed_factor 1.0, the starter's unit); our simulated token table uses an H100 as the reference card. Credits are settled in credits or, where needed, in money at cost price, and the legal vehicle is a convenant (agreement between public bodies) with standard contracts under it.

The model in [governance.md](governance.md) may still change, for example after lawyers' answers. Claude never invents rules, parameters or numbers on its own: if something is missing or looks wrong, ask.

Everything is a simulation. No real requests, data, credentials or capacity figures go through the network.

## Three hard invariants

Full text and reasons in [governance.md](governance.md). Never weaken these in code or tests.

1. **Fail closed.** A request without a data class is refused with a reason.
2. **`bijzonder` never leaves its owner.** Not to a node of another role, not to an external provider.
3. **`kritiek` leaves home only when the owner has no model of the needed class.** A capacity shortage is never a reason.

## Who owns what

| Role | Owns | Edits |
| --- | --- | --- |
| Runtime owner | Everything that runs: nodes, gateways, routing, log writer, occupancy view, demo runner. Chooses own tools and plans own steps. | Anything outside the rules owner's folders |
| Rules owner | What the rules say, as config and as code (rule checks and settlement), expected demo results, docs | Only `rules/`, `peakpool/settlement/`, `peakpool/plugins/` and `docs/` in this folder |

## Working rules for Claude Code

Both team members work with an AI coding assistant, and both assistants read this file. The lane rules apply to the lane of the person you work for, so they never block the other owner.

**Know your lane.** Your role (rules owner or runtime owner) is in your personal, untracked `CLAUDE.local.md`. If it is missing, ask the human once; do not guess from the task.

**Rules owner lane.** Edit only `rules/`, `peakpool/plugins/`, `peakpool/settlement/`, `docs/` in this folder, and the tests for that code. If the task needs a change anywhere else, stop and describe the change for the runtime owner instead of making it.

**Runtime owner lane.** Everything that runs and its tests. Do not edit the rules owner's folders; describe the change instead.

**Rules for both lanes.**

1. Never edit the starter's `tooling/`, the root `data/`, the root `docs/` or the starter's JSON schemas. The schemas are closed (`additionalProperties: false`), so a new field breaks the starter's loader and CI. Our own rule files live in `rules/` with their own schema, loader and test.
2. Tests first. Write the test from the expected result in [docs/demo-script.md](docs/demo-script.md) or [docs/process-logic.md](docs/process-logic.md), see it fail, then write the code.
3. Before a pull request, run the same commands as CI and make sure they pass:
   ```
   cd tooling && pytest
   cd submissions/peakpool && ruff check . && pytest
   ```
   Never skip or delete a test to make it pass.
4. Rule checks and settlement are deterministic Python. They never call a model, not even to explain a reason.
5. Label the simulation: every response, log line and screen says `simulated`.
6. Names follow the runtime owner's code and types. If code and docs disagree on a name, the code wins and the docs are updated in the same pull request.
7. One logical change per pull request. Update README, data and docs together.
8. Never commit credentials or API keys. Use environment variables.
9. Docs in English, identifiers in Dutch where the starter uses Dutch (`openbaar`, `kritiek`, `klein`, `uitvoering`).

## Naming rule (code of conduct)

- In data, config, tests, logs and the demo use only the starter's fictitious roles and ids: `ministerie`, `uitvoering`, `provincie`, `gemeenten`, and the starter's site ids such as `min-rc1`, `uvo-rc1`, `prov-dc1`, `gem-shared`.
- `staat` is one fictitious legal person with two sub-accounts (`ministerie`, `uitvoering`): work between them is internal, no balance change.
- Never map a fictitious role to a real organisation, and never put a real organisation name next to a simulated number. No verdicts on real organisations.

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

## Reading order

1. This file.
2. [docs/process-logic.md](docs/process-logic.md): what the code must do.
3. [docs/interface-contract.md](docs/interface-contract.md): log line and functions shared between runtime and rules code.
4. [docs/demo-script.md](docs/demo-script.md): demo steps with expected results.
5. [docs/requirements.md](docs/requirements.md) and [docs/team-plan.md](docs/team-plan.md).
6. [governance.md](governance.md) and [docs/decisions.md](docs/decisions.md) when you need the reason behind a rule.

## Licence

Code in this folder: Apache-2.0, like the starter. Rules, data and docs in this folder: CC BY 4.0. Material from the starter repository is credited to GovTechNL and contributors, with our changes marked.
