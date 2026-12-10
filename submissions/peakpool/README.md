# PeakPool

Government organisations lend each other spare GPU capacity at peak moments and settle in credits (1 credit = 1 normalised H100 GPU-hour). Sensitive data never moves: when a member is full, its intern and openbaar work moves out, so its own GPUs stay free for work that may not leave (displacement).

**Status: prototype.** Routing, gateways, the occupancy table, settlement and the core demo are built. Everything runs on simulated data and fictitious organisations; no real requests, capacity figures or models are involved. TODO(#8): the full list of what is built and what is only described.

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

## Licence

Code: Apache-2.0. Rules, data and documentation: CC BY 4.0. Built on the [OneGov #3 starter repository](https://github.com/govtechnl/onegov3-inferentie-netwerk) by GovTechNL.
