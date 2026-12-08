# PeakPool

Government organisations lend each other spare GPU capacity at peak moments and settle in credits (1 credit = 1 normalised H100 GPU-hour). Sensitive data never moves: when a member is full, its shareable work moves out, so its own GPUs stay free for work that may not leave (displacement).

**Status: skeleton.** Nothing below is built yet. Everything runs on simulated data and fictitious organisations; no real requests, capacity figures or models are involved.

## Layout

| Path | What | Owner |
|---|---|---|
| `peakpool/contract.py` | Shared types, `check()` and routing-step shapes, log line | Both (change by PR) |
| `rules/` | Rules and parameters as config | Tatiana |
| `peakpool/plugins/` | Rule checks as pure functions | Tatiana |
| `peakpool/settlement/` | Credits, tariff, ledger, `settle()` | Tatiana |
| `peakpool/router/`, `gateway/`, `log/` | Routing pipeline, gateways, decision log | Yannis |
| `governance.md`, `CLAUDE.md`, `docs/` | Design documents (not added yet) | Tatiana |

## Design documents

The design documents will live in this folder: `governance.md` (the leading document, #42), `CLAUDE.md` (working rules, #46) and `docs/` (process logic, interface contract and the other working docs). The shared contract between the two lanes is code: `peakpool/contract.py`.

## Run the tests

From the repository root, with pip:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e tooling
pip install -e "submissions/peakpool[dev]"
cd submissions/peakpool && pytest
```

Or with uv, from `submissions/peakpool/`: `uv run --extra dev pytest`.

## Licence

Code: Apache-2.0. Rules, data and documentation: CC BY 4.0. Built on the [OneGov #3 starter repository](https://github.com/govtechnl/onegov3-inferentie-netwerk) by GovTechNL.
