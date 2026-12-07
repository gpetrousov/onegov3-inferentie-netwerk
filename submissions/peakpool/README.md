# PeakPool

Government organisations lend each other spare GPU capacity at peak moments and settle in credits (1 credit = 1 normalised H100 GPU-hour). Sensitive data never moves: when a member is full, its shareable work moves out, so its own GPUs stay free for work that may not leave (displacement).

**Status: skeleton.** Nothing below is built yet. Everything runs on simulated data and fictitious organisations; no real requests, capacity figures or models are involved.

## Layout

| Path | What | Owner |
|---|---|---|
| `rules/` | Rules and parameters as config | Tatiana |
| `peakpool/plugins/` | Rule checks as pure functions | Tatiana |
| `peakpool/settlement/` | Credits, tariff, ledger, `settle()` | Tatiana |
| `peakpool/router/`, `gateway/`, `log/` | Routing pipeline, gateways, decision log | Yannis |

## Design documents

The model and its reasoning live at the repository root: [governance.md](../../governance.md) (leading document), [CLAUDE.md](../../CLAUDE.md), and [docs/](../../docs/README.md), starting with the [process logic](../../docs/process-logic.md) and the [interface contract](../../docs/interface-contract.md).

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
