# PeakPool

Government organisations lend each other spare GPU capacity at peak moments and settle in credits (1 credit = 1 GPU-hour on the reference GPU, speed factor 1.0; the token table uses the H100 as that reference card). Sensitive data never moves: when a member is full, its intern and openbaar work moves out, so its own GPUs stay free for work that may not leave (displacement).

**Status: prototype.** Routing, gateways, the occupancy table, settlement and the core demo are built. Everything runs on simulated data and fictitious organisations; no real requests, capacity figures or models are involved. The full list is in [What is built](#what-is-built-and-what-is-only-described).

## Layout

| Path | What | Owner |
|---|---|---|
| `rules/` | Rules and parameters as config | Tatiana |
| `peakpool/plugins/` | Rule checks as pure functions | Tatiana |
| `peakpool/settlement/` | Credits, tariff, ledger, `settle()` | Tatiana |
| `peakpool/router/`, `gateway/`, `log/` | Routing pipeline, gateways, decision log | Yannis |
| `peakpool/demo.py`, `occupancy.py`, `simulate.py`, `impact.py` | Core demo, occupancy table, before/after simulation, impact in the starter simulator | Yannis |
| `governance.md`, `docs/` | Design documents | Tatiana |

## Design documents

[governance.md](governance.md) is the leading document; [docs/README.md](docs/README.md) gives the reading order of the rest. The shared types and the rule-check signature are in `peakpool/contract.py`.

## Run the tests

From the repository root, with pip:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e tooling
pip install -e "submissions/peakpool[dev]"
cd submissions/peakpool && pytest
```

Or with uv, from `submissions/peakpool/`: `uv run --extra dev pytest`.

## Run the demo (simulated)

The core demo, steps 0 to 6 of [docs/demo-script.md](docs/demo-script.md), with one command. It runs the router in one process on a fixed simulated clock, so two runs print the same output.

```bash
python -m peakpool.demo
```

## Run the gateways (simulated)

One gateway per organisation over HTTP, all four in one process, on ports 8301 to 8304 (gemeenten, ministerie, provincie, uitvoering). The simulated clock runs 60 times faster than real time by default (`--speed`). A single request runs for only seconds, so use `--speed 1` to see it in the occupancy table.

```bash
python -m peakpool.gateway --all --speed 1
# make the Uitvoeringsorganisatie (fictief) and the Ministerie (fictief) busy, then send an intern batch request
curl -s localhost:8304/v1/simulate/busy -d '{"gpus": 12, "seconds": 3600}'
curl -s localhost:8302/v1/simulate/busy -d '{"gpus": 6, "seconds": 3600}'
curl -s localhost:8304/v1/chat/completions -H 'X-Data-Class: intern' -H 'X-Urgency: batch' \
  -H 'X-Task: samenvatten' -d '{"messages": [{"role": "user", "content": "..."}]}'
curl -s localhost:8303/federation/v1/status   # provincie's node now runs the guest work
python -m peakpool.occupancy                  # every node in one table: load, opened capacity, guest work
curl -s localhost:8304/v1/log                 # the log line, once provincie reports the work done
```

## What is built and what is only described

[governance.md](governance.md) is the spec. This list says which of its rules run as code. Everything runs on simulated data.

**Built**

| Part | Where |
|---|---|
| Routing pipeline: intake with fail closed, model size from the task type, own capacity first, the kritiek rule with the missing-model exception and its 10% cap, eligible nodes, node choice by earliest completion with a minimum gain (2 s interactief, 10 min batch, 0 s kritiek), slot claim, external provider, home queue. A request is never dropped | `peakpool/router/` |
| Displacement: when the clock moves, the requesting gateway routes the owner's queued intern and openbaar work again. Vertrouwelijk and bijzonder work keep their place, and running work never moves | `peakpool/router/route.py` |
| Slot claim as a simple yes or no from the receiving node. An external provider is assumed to always have capacity, so it gets no slot claim and no free-GPU check | `peakpool/router/slot_claim.py` |
| Admission at the receiving node: capacity opened to the network, the kritiek reserve, reserve windows for lent reserve (batch only) | `peakpool/plugins/capacity.py` |
| Gateways over HTTP, asynchronous: `202` with the routing decision, slot claim answered `202` or `429`, the receiving gateway reports finished work and the requesting gateway writes the log line | `peakpool/gateway/` |
| Occupancy table, from the same status the router uses. External providers are not shown | `peakpool/occupancy.py` |
| Metadata-only log line per request, with credits from the token table and energy in kWh | `peakpool/log/` |
| Settlement: credits, cost tariff, ledger with the ondergrens, settlement mode per request, money lines and monthly statement, fallback mode, year-end rule, `settle()` | `peakpool/settlement/` |
| Core demo, steps 0 to 6 of the demo script | `peakpool/demo.py`, [docs/demo-script.md](docs/demo-script.md) |
| Impact in the starter simulator (simulated) | `peakpool/impact.py`, [docs/impact.md](docs/impact.md) |

**Simplified in the prototype**

- The ondergrens is computed once, not every quarter, because the prototype simulates one day.
- `settle()` does not call the year-end rule yet, and an external line carries no amount.
- The year-end rule settles a leaving debtor only.
- Both gateways estimate tokens from the text length, about 4 characters per token. No model runs.
- Any requester may set a maximum price. The filter works in the router, but the HTTP gateways do not pass it yet.
- Pause counts per node are simulated values in `rules/nodes.yaml`. They only break ties.
- Two values in `rules/parameters.yaml` are not read by any code yet: `switches.settlement_frequency` and `log.retention`.

**Described in governance.md, not built**

- Publishing capacity slots in advance (the slot claim itself is built).
- Signing and hash-chaining of the log, and comparing the token counts of both gateways.
- Dedicated MIG slicing. Vertrouwelijk routing checks a config flag only.
- Gateway authentication (FSC, mutual TLS).
- Emergency mode.
- The pause rule.
- A queue for guest work at the receiving node: a node admits a guest at once or says no.
- A larger model on request.
- A call to a real model.
- The high-risk log filter (config switch only).
- A leased node for bijzonder work (config switch only, off).
- Booking batch work into the next open reserve window.
- Showing the price before a request is sent, and passing a maximum price through the HTTP gateways.
- The kritiek quota and its audit, and the quarterly review of the token table.
- The optional demo steps 7a to 11.

## Licence

Code: Apache-2.0. Rules, data and documentation: CC BY 4.0. Built on the [OneGov #3 starter repository](https://github.com/govtechnl/onegov3-inferentie-netwerk) by GovTechNL.
