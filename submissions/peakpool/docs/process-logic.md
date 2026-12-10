# Process logic

How PeakPool handles one request, settles it and resolves conflicts, in two diagrams. Read the section **PeakPool** first. The details further down open on demand. Derived from [governance.md](../governance.md), which wins if the two differ. This file adds no rules of its own.

> [!NOTE]
> **Everything here is a simulation.** Every organisation is a fictitious role from the starter repository, and every number is a simulated default from [rules/](../rules/). The participant `staat` is one fictitious legal person that covers the roles Ministerie (fictief) and Uitvoeringsorganisatie (fictief).

## PeakPool

1. **Fail closed.** Every request carries one of four data classes: `openbaar` (public), `intern` (internal), `vertrouwelijk` (confidential) or `bijzonder` (special, for example fiscal data). A request without a data class, or with any other value, is refused.
2. **Sensitive data stays.** `bijzonder` never leaves its owner. `vertrouwelijk` only runs on a dedicated GPU with a processing agreement. Only `openbaar` and `intern` may go to an external provider.
3. **Kritiek stays home** on the owner's reserve. It leaves only when the owner has no model of the needed size, or in emergency mode (described, not built).
4. **The same queue for everyone.** Urgency class first, then arrival order. Credits and money never buy priority.
5. **No herd on the free node.** This is our answer to the Braess warning in the brief, with two rules. The receiving node admits guest work only within the capacity it opened to the network, so its own users stay protected. A request leaves home only if it finishes clearly earlier elsewhere, at least 2 seconds for interactief and 10 minutes for batch work, which stops needless moves back and forth.
6. **Settlement reads only the log.** Credits at one network rate per model, or money at the executor's cost price.

**Occupancy view** (built, simulated: `python -m peakpool.occupancy`). Every node publishes its free capacity, the capacity it opened to the network, whether a reserve window is open, and its queue length. One shared table shows this per node, like a grid congestion map. It reads the same status the router uses, so what people see and what the router decides cannot differ. External providers are not in the table, because we assume they always have capacity.

**Measured impact.** Displacement lifts the peaking organisation from 7% to 10% of its own users served on time, and our `vertrouwelijk` rule brings it back to 7%. What this means is in [section 3](#3-displacement-and-its-limit).

| Question in the brief | Where |
| --- | --- |
| Routing between legally separate organisations | [Section 1](#1-routing-a-request) |
| Occupancy per location, like grid congestion | Occupancy view above |
| Priority when capacity is scarce | Rule 4 above, [section 2](#2-at-the-receiving-node) |
| Fair and traceable settlement | [Section 4](#4-settlement) |
| Fiscal data never leaves its organisation | Rule 2 above, [section 3](#3-displacement-and-its-limit) |
| Coordination given the Braess warning | Rule 5 above, [section 2](#2-at-the-receiving-node) |

## 1. Routing a request

At the gateway of the organisation that sends the request. The gateway sets the requesting organisation itself and never takes it from the client.

**Over HTTP** (`peakpool/gateway`, built, simulated). Each organisation runs one gateway. The requesting gateway answers its client at once with the routing decision (asynchronous: `202`, or `400` when refused). It claims a slot at another organisation's node through that node's gateway, which re-checks its own rules and answers yes (`202`) or no (`429`). When the work is done, the receiving gateway reports it back, and the requesting gateway then writes the log line. Work that runs at home is logged when it is done, the same as in the simulation. The external providers are simulated inside every gateway. No model runs: the client gets the routing decision, not a model answer, and both gateways estimate the tokens from the text length, about 4 characters per token. The call to a real model is described, not built. How to run the gateways is in the [README](../README.md#run-the-gateways-simulated).

```mermaid
flowchart TD
    A["Request arrives at its own gateway<br/>data class, urgency, task type, estimated tokens"] --> B{"Valid<br/>data class?"}
    B -- "no or missing" --> R["Refused with a reason<br/>fail closed"]
    B -- "yes" --> C["Task type sets the model size<br/>klein, middel, groot or embedding<br/>a larger model on request: described, not built"]
    C --> D{"Free own GPU<br/>with that model?"}
    D -- "yes" --> H["Runs at home"]
    D -- "no" --> U{"Urgency?"}
    U -- "kritiek" --> K{"Does the owner have<br/>a model of that size<br/>on its own nodes?"}
    K -- "yes" --> Q["Waits in the home queue<br/>never dropped"]
    K -- "no: missing-model<br/>exception" --> N
    EM["Emergency mode<br/>declared by a person<br/>described, not built"] -. "kritiek of the affected participant" .-> N
    U -- "interactief or batch" --> N["Check every other participant's node<br/>see the 6 checks below"]
    N --> F{"Any eligible<br/>node?"}
    F -- "yes" --> G["Pick the earliest expected completion<br/>tie: fewest pauses this month<br/>price only filters: optional max price"]
    G --> GA{"Gain over waiting at home<br/>at least 2 s interactief,<br/>10 min batch, 0 kritiek?"}
    GA -- "yes" --> S["Claims a slot, the node says yes<br/>runs at the receiving node<br/>a no tries the next eligible node"]
    GA -- "no" --> Q
    F -- "no" --> X{"openbaar or intern,<br/>5 data conditions met,<br/>requester's own contract?"}
    X -- "yes" --> E["Runs at an external provider"]
    X -- "no" --> Q
    Q -. "intern or openbaar of the owner,<br/>each time the clock moves:<br/>routed again (displacement)" .-> D

    classDef run fill:#d4edda,stroke:#2e7d32,color:#1b1b1b
    classDef wait fill:#fff3cd,stroke:#b7791f,color:#1b1b1b
    classDef refuse fill:#f8d7da,stroke:#c62828,color:#1b1b1b
    classDef described fill:#f2f2f2,stroke:#888888,stroke-dasharray:6 4,color:#444444
    class H,S,E run
    class Q wait
    class R refuse
    class EM described
    classDef step fill:#ffffff,stroke:#57606a,color:#1b1b1b
    class A,B,C,D,U,K,N,F,G,GA,X step
```

**Displacement** (built, at the requesting gateway). Each time the clock moves, the requesting gateway takes the owner's queued `intern` and `openbaar` work out of its home queue and routes it again through the steps above. `vertrouwelijk` and `bijzonder` work keep their place. Running work never moves. The effect and its limit are in [section 3](#3-displacement-and-its-limit).

| Data class | At home | On another participant's node | At an external provider | Sharing a GPU with others |
| --- | --- | --- | --- | --- |
| `openbaar` (public) | Yes | Yes | Only with all 5 data conditions | Shared batching allowed |
| `intern` (internal) | Yes | Yes | Only with all 5 data conditions | Shared batching allowed |
| `vertrouwelijk` (confidential) | Yes | Only on a dedicated GPU or MIG slice, and only with a processing agreement | Never | Never |
| `bijzonder` (special, for example fiscal data) | Yes | Never. A leased node under the owner's control is a lawyer question: a config switch exists and stays off, the node itself is not built | Never | Never |

**The 5 data conditions** that every external provider's contract must meet:

1. Processing and storage only in the EU, by a provider not subject to foreign laws that can force disclosure.
2. Zero data retention: prompts and outputs are not stored after the response.
3. No use of prompts or outputs to train or improve models.
4. A processing agreement under art. 28 AVG (GDPR) when personal data may be involved.
5. BIO2 security terms for suppliers, with a right to audit and incident reporting.

<details>
<summary><b>The 6 checks for a node, kritiek, start mode and batch booking</b> (click to open)</summary>

**Missing-model exception** (rule 3, built). Kritiek runs at another participant within at most 10% of that host's capacity, and it counts against the requester's kritiek quota. The quota is not set yet, so the prototype does not enforce it. A shortage of capacity is never a reason to use it. Emergency mode is in section 5.

**The 6 checks for a node of another participant**, in this order. A node that fails one is rejected, and the log line names the reason.

1. **Data class.** As in the table above.
2. **Urgency.** The node accepts this urgency class from guests.
3. **Security level.** The node has the security level the request needs.
4. **Model.** The node hosts a model of the needed size.
5. **Admission.** Room inside the capacity the node opened to the network, see section 2.
6. **Price.** The price is under the requester's maximum price, if the requester set one. Any requester may set one. Price is a filter, never a priority. The HTTP gateways do not pass a maximum price yet (described, not built).

**High-risk use.** A request with a high-risk label under the AI Act goes only to nodes that keep the logs the deployer needs. Described, not built.

**Minimum gain** (rule 5). The gain compares running elsewhere with waiting at home, so a request also leaves when the expected wait at home is too long. Kritiek under the missing-model exception has a minimum gain of 0. The starter routes batch work to the cheapest site; we route every class by time.

**Municipalities in start mode** have no own nodes. They use the money track, and their kritiek work stays outside the network: the gateway refuses a kritiek request from a participant without own nodes, with that reason.

**Batch that can wait** may book a slot in the next open reserve window, for example 22:00 at the Provincie (fictief), instead of waiting in the home queue. Described, not built.

</details>

## 2. At the receiving node

What the receiving node does with a guest request.

1. **Admission** (built). Guest work is admitted only on a free GPU inside the capacity the host opened to the network. Batch work may also use the host's lent kritiek reserve, but only inside a reserve window the host declared in advance, for example 22:00 to 06:00 and weekends. Otherwise the work is not admitted, and the router does not pick this node. Before sending, the router claims a slot, and the node answers yes or no against its own current state. A no puts the node on the rejected list, and the router tries the next eligible node, then the external provider, then the home queue. External providers are not claimed, and we assume they always have capacity. The slot claim is built as a simple yes or no check (`peakpool/router/slot_claim.py`). Publishing slots in advance is described, not built. There is no fee for keeping the reserve available, because it exists for the host's own kritiek work.
2. **Queue.** The same order as everywhere (rule 4). The host's own kritiek always goes first. A guest's kritiek comes after it, and only under the missing-model exception or in emergency mode. In the prototype the node keeps no queue for guest work: it admits a guest at once or answers no. A queue for guests at the receiving node is described, not built. That the host's own kritiek goes first is built as an admission check: no guest kritiek is admitted while the host's own kritiek waits.
3. **Run.** The receiving gateway reports the finished work, and the requesting gateway writes the log line with the credits from the token table. Both gateways estimate the tokens the same way. Comparing the two counts and signing the line are described, not built. The guest pays only for executed work.
4. **Pause rule** (described, not built). When the host's own kritiek arrives on a lent reserve, the node takes no new guest requests and lets the running ones finish, so no work is lost. The guest is told at once what is done, what remains and an estimated resume time, which is never a promise. If the pause lasts longer than 30 minutes, the router offers to move the rest to another free node.

<details>
<summary><b>Abuse checks on the pause rule</b> (click to open)</summary>

Kritiek labels fall under a quota per participant and are audited by the internal auditor. Pause counts per node are public and break ties in routing, so nodes that pause often get guest work last. More than 5 pauses a month leads to a review by the network council. In the prototype only the tie-break is built, on a simulated pause count per node in `rules/nodes.yaml`. The quota, the audit and the review are described, not built.

</details>

## 3. Displacement and its limit

When the owner's site is full, its `intern` and `openbaar` work leaves first, and the freed own GPU runs the waiting `bijzonder` work. `vertrouwelijk` work is not displaced. The requesting gateway does this as part of routing, see [section 1](#1-routing-a-request). Moved work goes out once the network or the owner's external provider has room. Otherwise it keeps its place in the home queue. The log line of moved work says "moved out of the home queue (displacement)".

Measured in the starter's simulator, the share of own users of the peaking organisation served within the norm:

| Routing | Within norm |
| --- | --- |
| Starter, naive | 35% |
| Starter, coordinated | 7% |
| PeakPool displacement | 10% |
| PeakPool displacement and our `vertrouwelijk` rule | 7% |

Displacement gives a small gain, and our own `vertrouwelijk` rule takes it away again. In the peak hours, work that may not leave nearly fills this organisation's own node, so no routing rule can fix this peak. **Routing helps peaks of shareable work. A peak of `bijzonder` work needs capacity under the owner's own control**, such as more own GPUs or a leased node (lawyer question 8). Details are in [impact.md](impact.md).

## 4. Settlement

```mermaid
flowchart TD
    L["Log line of executed work"] --> W{"Where did it run?"}
    W -- "own GPUs" --> Z["Nothing to settle"]
    W -- "external provider" --> EX["The buyer pays the provider's price<br/>and charges it on at that price, no credits"]
    W -- "another participant's node" --> SL{"Same legal person?<br/>for example two roles inside staat"}
    SL -- "yes" --> INT["Internal: no balance change<br/>sub-accounts as information only"]
    SL -- "no" --> M{"settlement_mode"}
    M -- "fallback, if the lawyers rule<br/>the exchange in kind taxable" --> FB["Money every month<br/>both sides invoice gross,<br/>only the difference is paid"]
    M -- "credits, the default" --> CT{"Both on the credit track,<br/>and the requester stays at or<br/>above its ondergrens?"}
    CT -- "yes" --> CR["Credits<br/>executor plus, requester minus<br/>one network rate per model<br/>the sum of all balances stays 0"]
    CT -- "no" --> MO["Money<br/>credits times the executor's cost tariff<br/>on the monthly invoice"]

    classDef money fill:#dbe9fb,stroke:#1f5fbf,color:#1b1b1b
    classDef plain fill:#ffffff,stroke:#57606a,color:#1b1b1b
    class EX,FB,CR,MO money
    class Z,INT plain
    classDef step fill:#ffffff,stroke:#57606a,color:#1b1b1b
    class L,W,SL,M,CT step
```

**Built** in `peakpool/settlement/`: credits per request, the cost tariff, the ledger with the ondergrens, the settlement mode per request, money lines with the monthly statement, the fallback and the year-end rule. `settle()` reads the log and settles every line. An external line carries no amount yet: the provider's price is described, not built.

**Unit.** 1 credit = 1 GPU-hour on the starter's reference GPU (speed factor 1.0). The token table uses the H100 as that reference card.

**Two prices, two jobs.** Credits use one network rate per model, so a request costs the same wherever it runs and no node gains from inflating its own metering. Every payment in money uses the executor's own cost tariff, so each provider recovers at least its full cost price, as the Wet markt en overheid (Market and Government Act) requires. The tariff comes from one formula for all participants, shown below.

<details>
<summary><b>Credits per request, token table, cost tariff, calendar, year-end rule and fallback</b> (click to open)</summary>

**One request in credits.** credits = input tokens / 1M × input rate + output tokens / 1M × output rate, at the rate of the model actually used. Both gateways count the tokens, and a log entry is signed only when the two counts match (comparing and signing described, not built). A request that would cross the ondergrens is billed in money as a whole. A money line is logged, but not booked in credit balances.

**Credits per 1M tokens** (simulated, from published H100 benchmarks times 3)

| Model size | Input | Output |
| --- | --- | --- |
| klein, about 8B | 0.012 | 0.04 |
| middel, about 24B | 0.04 | 0.10 |
| groot, about 70B | 0.12 | 0.26 |
| embedding | 0.001 | none |

One A100 hour counts as 0.67 credit (SURF weights). The method is in [token-table-method.md](token-table-method.md). Worked example: 20M input and 2M output tokens on a groot model = 20 × 0.12 + 2 × 0.26 = 2.92 credits.

**Cost tariff.** One shared formula for every participant. Each participant enters its inputs once a year in a participant register, and nobody sets a price by hand. There is no surcharge or discount per urgency class, so every starter `price_multiplier` is 1.0.

```
tariff (EUR per reference GPU-hour) =
  (depreciation over 4 to 5 years + electricity and cooling + data centre space
   + staff + licences + overhead + financing)
  / (0.60 × available reference GPU-hours per year)
```

At year end the actual costs feed next year's inputs, and the 60% norm stays. Utilisation below the norm is reported to the council.

**When what happens**

| When | What |
| --- | --- |
| Every request | Routing decision, log line, then a credit line, a money line or an internal line |
| Every month | Euro statement per participant from the log, with hours received as cost and hours given as income. Invoices for the money track, deals across tracks and work below the ondergrens |
| Every quarter | Ondergrens recalculated: 10% of the capacity opened (the prototype computes it once, for its one simulated day). Token table review from measured data: at most 20% change, published 1 month ahead, takes effect unless a majority of the council objects within 2 weeks |
| Every year | Track choice, tariff inputs checked by internal audit, tariff reconciled with the hours actually sold |
| Year end | Year-end rule, below |
| Leaving | A participant that leaves settles its whole balance in money at cost price. The prototype settles only a leaving debtor |

**Year-end rule** (built as a function in `settlement/year_end.py`, not yet called by `settle()`). For each debtor, cap = plafond × annual turnover in the network (hours given plus hours received), with plafond 5% by default. Debt up to the cap carries over. Debt above it is split among the creditors pro rata to their positive balances, and the debtor pays each portion in money at that creditor's cost tariff. The creditor's balance goes down by the same hours, and a creditor may stay above the cap. If the lawyers reject carry-over, plafond 0 settles all debt.

**Fallback if the lawyers rule the hour-for-hour exchange taxable.** One switch, `settlement_mode = fallback`, shown in the diagram. Credits stay the unit of account and are only used inside `staat`. Track choice, plafond and ondergrens then stop applying.

</details>

## 5. Governance and escalation

**Legal vehicles, in stages.** Reasons and lawyer questions are in governance.md.

1. **Now:** a convenant (agreement) under GDI governance.
2. **Under it:** one standard service agreement per host-guest pair, a processing agreement, and a joint-controller arrangement for the routing log.
3. **Beside it:** external procurement contracts with the 5 data conditions.
4. **Later, if the network grows:** a gemeenschappelijke regeling (joint arrangement) or a framework law.

**Who decides.** A network council sets the rules, an operations team handles daily peaks, and each owner can always take back its own reserve.

<details>
<summary><b>Who decides what, in detail</b> (click to open)</summary>

| Level | Who | Decides |
| --- | --- | --- |
| Network council | One seat per organisation, meets twice a year | Rules, the data class table, the cost formula, the token table, plafond, ondergrens, kritiek quotas, new participants. Simple majority, two thirds for settlement rules and the convenant. Each owner has a veto on rules about its own `bijzonder` data and its own kritiek reserve |
| Operations team | One operator per participant, a rotating duty coordinator | Routing thresholds such as the minimum gain, each change approved by two operators from different organisations. Publishes the token table. Declares and once extends emergency mode |
| Each participant | Its own operator | Takes back its lent reserve for its own kritiek work. No network decision can take this away |

Thresholds live in configuration, so they change without new signatures. The data class table and the fiscal secrecy rules change only through the council.

</details>

**Escalation.** Conflicts go up this path:

1. The operators of both sites resolve it with the routing log, within 1 working day.
2. If they do not agree, the duty coordinator of the operations team decides.
3. On appeal, or in a conflict about the rules, the network council decides.
4. A conflict between layers of government goes to the OBDO, the existing government-wide consultation table.

This only works if no party can change the log afterwards, so each gateway signs its entries, entries are chained by hash, and both parties keep a copy. Signing and the hash chain are described, not built.

<details>
<summary><b>Emergency mode (described, not built)</b> (click to open)</summary>

Rare, network-wide and started by a person.

- **Trigger.** Only an event from a list agreed in advance: a cyber incident, an outage at a participant or a declared government crisis. An ordinary shortage is never a trigger.
- **What changes.** Guest batch work on other sites pauses. The affected participant's kritiek may run on other participants' capacity, first among guest work but after the host's own kritiek. `bijzonder` still never leaves its owner.
- **End.** When the event is over, and at the latest after 72 hours. The operations team may extend it once, and any further extension needs the council. The council reviews every use afterwards.

| | Pause rule | Emergency mode |
| --- | --- | --- |
| How often | Frequent | Rare |
| Scope | One node, the owner's own lent reserve | The whole network |
| Started by | Automatic, when the owner's kritiek arrives | The duty coordinator, a person |
| Ends | When the owner's kritiek is done | When the event is over, at most 72 hours unless extended |

</details>

## Reference for builders

<details>
<summary><b>Objects the code needs</b> (click to open)</summary>

| Object | Values | Note |
| --- | --- | --- |
| Data class | `openbaar`, `intern`, `vertrouwelijk`, `bijzonder` | Rules 1 and 2 |
| Urgency class | `kritiek`, `interactief`, `batch` | Decides queue order, nothing else |
| Task type | from the starter's `task_models` table | Maps to a model size class |
| Model size class | `klein` (about 8B), `middel` (about 24B), `groot` (about 70B), `embedding` | Starter class names |
| Settlement track | `credit`, `money` | Chosen per participant per year. A participant without own nodes (start mode) is on the money track only |
| Participant | legal party for settlement | `staat` has two sub-accounts, see the note at the top |
| Node | a site with GPUs | Publishes status, capacity opened, reserve windows, models, security level, dedicated slices, cost tariff, pause statistics |

</details>

<details>
<summary><b>Parameters and who changes them</b> (click to open)</summary>

| Parameter | Default | Who changes it |
| --- | --- | --- |
| ondergrens (negative balance limit) | 10% of capacity opened per quarter | Network council |
| plafond (year-end debt cap) | 5% of annual turnover; fallback 0 | Network council |
| Missing-model kritiek share | at most 10% of host capacity | Network council |
| Kritiek quota per participant | not set yet | Network council |
| Pause move-offer threshold | 30 minutes | Council sets, two operators approve a change |
| Pause review threshold | 5 pauses per month | Council sets, two operators approve a change |
| Minimum gain | 2 s interactief, 10 min batch | Operations team, two operators from different organisations |
| Utilisation norm in the tariff | 60% | Network council |
| Token table change limit | 20% per quarter | Network council, written procedure |
| Node deviation review | 30% from the network rate | Network council |
| Emergency mode | at most 72 h, one extension | Duty coordinator, operations team, council |
| Reserve windows | for example 22:00 to 06:00 and weekends | Each owner |
| Operator dispute resolution | 1 working day | Escalation path |

</details>

<details>
<summary><b>One log line</b> (click to open)</summary>

Request id, requesting organisation, executing node, data class, urgency class, task type, model and the reason for it, input and output tokens, credits, settlement mode (credits, money or internal), tariff used, energy in kWh, routing reason and rejected nodes, timestamp, and the signatures of both gateways. Never prompts or outputs.

The prototype's field names are in `LogRecord` in [peakpool/contract.py](../peakpool/contract.py). In the prototype, settlement mode and euro amounts are derived by `settle()`, not written in the line, and signatures are described, not built.

</details>

Licence: CC BY 4.0. Material from the starter repository is credited to GovTechNL and contributors, with our changes marked.
