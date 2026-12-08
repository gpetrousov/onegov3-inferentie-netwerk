# Interface contract between runtime code and rules code

A draft that the runtime owner adapts where needed, here or in code. If a field or function name changes, update this file in the same pull request, because the settlement code reads the log.

## Log line

One JSON line per request. Never prompts or outputs.

| Field | Meaning |
| --- | --- |
| `simulated` | Always `true` in this prototype |
| `request_id` | Unique id |
| `ts` | Timestamp |
| `requesting_org` | Node or organisation id of the requester, set by its own gateway, never by the client |
| `participant` | Settlement party (legal person) of the requester. Roles that belong to one legal person share one participant, with sub-accounts; the mapping lives in our rules config, never as a real organisation name |
| `executing_node` | Node that ran the work |
| `executing_participant` | Settlement party of the executor |
| `data_class` | `openbaar`, `intern`, `vertrouwelijk`, `bijzonder` |
| `urgency` | `kritiek`, `interactief`, `batch` |
| `task_type` | From the starter's `task_models` |
| `size_class` | `klein`, `middel`, `groot`, `embedding` |
| `model` | Model actually used |
| `model_reason` | Why this model (task table, or larger model requested) |
| `decision` | Routing outcome (run at home, run at another node, external, wait, refused); the runtime owner picks the exact values |
| `routing_reason` | Human-readable reason |
| `queue_wait_s` | Seconds the request waited in the home queue before it ran (0 if it ran at once). `wait` as a decision is logged only for a request still waiting when the run ends |
| `rejected_nodes` | List of node and reason |
| `tokens_in`, `tokens_out` | Actual token counts |
| `executed_share` | Share of the work executed (below 1 after a pause) |
| `credits` | From `credits_for` |

Settlement mode and euro amounts are not in the line; `settle()` derives them. The full design also has tariff used, energy in kWh and signatures of both gateways (signing described, not built).

## Functions the runtime imports

```python
check(request, node, params) -> ("allow" | "deny" | "wait", reason)   # every rule check in peakpool/plugins/
credits_for(size_class, tokens_in, tokens_out) -> float
compute_tariffs(rules_dir) -> {node: euro per normalised GPU-hour}
settle(log_path, rules_dir) -> balances, money_lines, internal_lines
```

- Rule checks are deterministic, never call a model, and always return a reason.
- Size class names follow the starter: `klein`, `middel`, `groot`, `embedding`.
- All values are simulated, and organisations are the starter's fictitious roles.
- `settle()` must keep the sum of all credit balances at 0. A test checks this.
