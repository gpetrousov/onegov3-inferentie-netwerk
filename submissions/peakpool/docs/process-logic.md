# Process logic (build spec)

What happens to one request, what happens at the receiving node, how it is settled, and which numbers are parameters. Derived from [governance.md](../governance.md), which wins if the two differ. All values are simulated defaults. Every organisation is a fictitious role: Ministerie (fictief), Uitvoeringsorganisatie (fictief), Provincie (fictief), Gemeentelijke samenwerking (fictief), Gemeente A/B (fictief).

## Objects the code needs

| Object | Values | Note |
| --- | --- | --- |
| Data class | `openbaar`, `intern`, `vertrouwelijk`, `bijzonder` | Missing class = request refused (fail closed) |
| Urgency class | `kritiek`, `interactief`, `batch` | Decides queue order, nothing else |
| Task type | from the starter's `task_models` table | Maps to a model size class |
| Model size class | `klein` (~8B), `middel` (~24B), `groot` (~70B), `embedding` | Starter class names |
| Settlement track | `credit`, `money` | Chosen per participant per year. A participant without own nodes (start mode) is on the money track only |
| Participant | legal party for settlement | Minbzk and Belastingdienst together are one participant, the Staat, with two sub-accounts |
| Node | a site with GPUs | Publishes status, capacity opened, reserve windows, models, security level, cost tariff, pause statistics |

## Where each data class may run

| Data class | Own organisation | Other participant | External provider | GPU sharing |
| --- | --- | --- | --- | --- |
| openbaar | Yes | Yes | Yes, only with all 5 data conditions | Shared batching allowed |
| intern | Yes | Yes | Yes, only with all 5 data conditions | Shared batching allowed |
| vertrouwelijk | Yes | Yes, with a processing agreement | No | Only a dedicated MIG slice or GPU |
| bijzonder | Yes | No (leased node only if lawyers confirm, not in prototype) | Never | Never |

The 5 data conditions for an external provider: EU only and no foreign disclosure laws, zero data retention, no training on prompts or outputs, a processing agreement when personal data may be involved, BIO2 supplier terms with audit right and incident reporting.

## Request flow at the requesting gateway

1. **Data class.** No label means refuse. The requesting organisation is set by its own gateway, never by the client.
2. **Model for the task.** Task type gives the model size class from the routing table. A requester may ask for a larger model and then pays that model's credit rate. Log the reason.
3. **Own capacity first.** If there is room at home, run at home.
4. **Kritiek check.** Kritiek stays at home and waits there. It may leave only if the requester has no model of the needed class (missing-model exception) or the network is in emergency mode. The missing-model exception applies only to participants with their own nodes. A participant without nodes (start mode, for example a municipality without GPUs) keeps its kritiek work outside the network.
5. **Eligible network nodes.** A node is eligible only if it fits the data class, has the required security level, has the model, has capacity opened to the network and, for a lent reserve, an open reserve window. Bijzonder never passes this filter. A request with a high-risk label (AI Act) goes only to nodes that keep the logs the deployer needs (described, not built).
6. **Choice of node.** Earliest expected completion. Move only if the gain is above the minimum gain (2 s interactief, 10 min batch, 0 s kritiek under the missing-model exception). Pause statistics break ties. Price is not a criterion. A money-track requester may set a maximum price as a filter. Batch is routed by time, not by cost.
7. **Slot confirmation.** Claim a slot at the receiving node before sending. The node answers yes or no against its own current state: only within its opened capacity and reserve windows (admission control). A no puts the node on the rejected list and the router tries the next eligible node, then the external provider, then the home queue. External providers are not claimed: we assume they always have capacity. Built as a simple yes/no check (`peakpool/router/slot_claim.py`); publishing slots in advance is described, not built.
8. **No room in the network.** Use an external provider only for openbaar or intern data, under the requester's own procurement contract, with all 5 data conditions. Otherwise wait in the home queue. A request is never dropped.

Every decision goes into the log with destination, reason and rejected nodes.

**Over HTTP** (`peakpool/gateway`, built, simulated). Each organisation runs one gateway. The requesting gateway answers its client at once with the routing decision (asynchronous: `202`, or `400` when refused). It claims a slot at another organisation's node through that node's gateway, which re-checks its own rules and answers yes or no. When the work is done, the receiving gateway reports it back, and the requesting gateway then writes the log line. Work that runs at home is logged when it is done, the same as in the simulation. The external providers are simulated inside every gateway. <!-- TODO(review #40): the client gets the routing decision, not an OpenAI chat completion; tokens are estimated from the text length (about 4 characters per token) by both gateways. -->

```mermaid
flowchart TD
    A[Request at own gateway] --> B{Data class label?}
    B -- no --> R[Refuse with reason: fail closed]
    B -- yes --> C[Task type gives model size class, reason logged]
    C --> D{Room at home?}
    D -- yes --> H[Run at home]
    D -- no --> E{Urgency kritiek?}
    E -- yes --> E2{Missing-model exception or emergency mode?}
    E2 -- no --> W[Wait in home queue]
    E2 -- yes --> F
    E -- no --> F{Eligible network node?}
    F -- yes --> G{Gain above minimum gain?}
    G -- no --> W
    G -- yes --> S[Slot confirmed by receiving node: admission control]
    S --> X[Run at receiving node, log line]
    F -- no --> Y{openbaar or intern, own external contract, 5 data conditions?}
    Y -- yes --> Z[External provider]
    Y -- no --> W
```

An external provider is tried only when no eligible node exists in the network. If a node exists but the gain is below the minimum, the request waits at home. Kritiek under an exception continues to the eligible-node check. Bijzonder is never eligible, so it always ends at home.

## At the receiving node

- **Admission control.** Accept guest work only within the capacity opened to the network and inside declared reserve windows. This, not the minimum gain, is the main protection against overload (the Braess warning in the brief).
- **Queue.** Urgency class first, arrival order within a class. Settlement track and credit balance never change the order.
- **Missing-model kritiek from a guest.** Served after the host's own kritiek, within at most 10% of host capacity, counted against the requester's kritiek quota.
- **Emergency kritiek from a guest.** First among guest work, after the host's own kritiek. Bijzonder still never leaves its owner.
- **Displacement.** When the owner's intern or openbaar work moves out, the freed home GPU runs the waiting bijzonder work. This is the main relief for fiscal work. Vertrouwelijk work is not displaced. Each time the clock moves, the requesting gateway routes the owner's queued intern and openbaar work again through the steps above, so it moves out once the network (or the owner's external provider) has room. Otherwise it keeps its place in the home queue. Running work never moves. The log line of moved work says "moved out of the home queue (displacement)". <!-- TODO(review #25): this runs at the requesting gateway, not the receiving node; move the bullet to the request flow section. -->

## Lending the kritiek reserve and the pause rule

The owner keeps a reserve for its own kritiek work. It lends the reserve only for batch work and only inside reserve windows it declares in advance, for example 22:00 to 06:00 and weekends. There is no availability fee; the guest pays only executed work.

When the owner's kritiek work arrives on a lent reserve:

1. The node stops taking new guest requests and finishes the running ones. No work is lost.
2. The guest is told at once what is done, what remains and an estimated resume time (an estimate, never a promise).
3. If the pause lasts longer than 30 minutes, the router offers to move the rest to another free node.
4. The guest pays only for executed work.

Abuse checks: pause statistics per node are public and used by the router; kritiek labels fall under a quota per participant and are audited; more than 5 pauses a month triggers a council review.

## Emergency mode (described, not built)

The duty coordinator of the operations team switches it on, only for an event from a pre-agreed list (cyber incident, outage at a participant, declared government crisis). An ordinary capacity shortage is never a trigger. Guest batch work on other sites pauses, and the affected participant's kritiek may run elsewhere as described above. It ends when the event is over, at the latest after 72 hours. The operations team may extend it once; further extension needs the council.

## Settlement of one request

1. **Credits.** credits = input tokens / 1M × input rate + output tokens / 1M × output rate, using the rate of the model actually used. Both gateways count tokens; a log entry is signed only when the counts match (signing described, not built).
2. **Same legal person.** Work between Minbzk and Belastingdienst is internal: no balance change, only sub-account information.
3. **Both sides on the credit track and the requester stays at or above the ondergrens.** Pay in credits: executor +credits, requester −credits. The sum of all balances stays 0.
4. **Otherwise in money.** At least one side on the money track, or the request would cross the ondergrens (the whole request is then billed in money): credits × the executor's cost tariff in euro per normalised GPU-hour, on the monthly invoice. Logged, not booked in credit balances.
5. **External provider.** The buyer pays the provider's own price and charges it on at that price. No credits.

| Model size | Credits per 1M input tokens | Credits per 1M output tokens |
| --- | --- | --- |
| klein, ~8B | 0.012 | 0.04 |
| middel, ~24B | 0.04 | 0.10 |
| groot, ~70B | 0.12 | 0.26 |
| embedding | 0.001 | none |

1 credit = 1 normalised H100 GPU-hour. One A100 hour = 0.67 credit (SURF weights). Values are benchmark × 3, simulated; method in [token-table-method.md](token-table-method.md). Worked example: 20M input + 2M output tokens on a large model = 20 × 0.12 + 2 × 0.26 = 2.92 credits.

## Cost tariff

One shared formula for every participant, inputs entered yearly in a participant register, nobody sets a price by hand. No surcharge or discount per urgency class: every starter `price_multiplier` is 1.0.

```
tariff (EUR per normalised GPU-hour) =
  (depreciation over 4 to 5 years + electricity and cooling + datacenter space
   + staff + licences + overhead + financing)
  / (0.60 × available normalised GPU-hours per year)
```

At year end the actual costs feed next year's inputs; the 60% norm stays; utilisation below the norm is reported to the council.

## Calendar

| When | What runs |
| --- | --- |
| Every request | Routing, log line, credits or money line |
| Monthly | Euro statement per participant from the log (received = cost, given = income); invoices for money track, cross-track deals and work at the ondergrens |
| Quarterly | Ondergrens recalculated from capacity opened; token table review: network average of measured GPU-hours per 1M tokens, max ±20% change, published 1 month ahead, takes effect unless a majority of council seats objects within 2 weeks |
| Yearly | Track choice; tariff inputs and audit; tariff reconciliation; year-end rule |

**Year-end rule.** For each debtor: cap = plafond × annual turnover (hours given + hours received). Debt above the cap is split among creditors pro rata to their positive balances. The debtor pays each portion in money at that creditor's cost tariff, and the creditor's balance goes down by the same hours. Debt up to the cap carries over. A creditor may stay above the cap. A participant that leaves settles its whole balance in money.

**Fallback if lawyers rule the hour-for-hour exchange taxable.** Money settlement between separate legal persons only, monthly, both sides invoice gross and only the difference is paid. Credits remain the unit of account and stay only inside the Staat. Track choice, plafond and ondergrens then stop applying. This is one config switch (`settlement_mode = fallback`).

## Parameters

All values are proposals to test and live in configuration, not in code.

| Parameter | Default | Who changes it |
| --- | --- | --- |
| ondergrens (negative balance limit) | 10% of capacity opened per quarter | Network council |
| plafond (year-end debt cap) | 5% of annual turnover; fallback 0 | Network council |
| Missing-model kritiek share | max 10% of host capacity | Network council |
| Kritiek quota per participant | not set yet | Network council |
| Pause move-offer threshold | 30 minutes | Council sets, two operators approve a change |
| Pause review threshold | 5 pauses per month | Council sets, two operators approve a change |
| Minimum gain | 2 s interactief, 10 min batch, 0 s kritiek | Operations team, two operators from different organisations |
| Utilisation norm in tariff | 60% | Network council |
| Token table change limit | ±20% per quarter | Network council, written procedure |
| Node deviation review | 30% from network rate | Network council |
| Emergency mode | max 72 h, one extension | Duty coordinator, operations team, council |
| Reserve windows | e.g. 22:00 to 06:00 and weekends | Each owner |
| Operator dispute resolution | 1 working day | Escalation path |

## One log line

Request id, requesting organisation, executing node, data class, urgency class, task type, model and reason for it, input and output tokens, credits, settlement mode (credits, money, internal), tariff used, energy in kWh, routing reason and rejected nodes, timestamp, signatures of both gateways. Never prompts or outputs.

The prototype's field names are in `LogRecord` in [peakpool/contract.py](../peakpool/contract.py). In the prototype, settlement mode and euro amounts are derived by `settle()`, not written in the line, and signatures are described, not built.
