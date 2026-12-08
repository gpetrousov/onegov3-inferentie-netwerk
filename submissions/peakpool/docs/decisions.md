# Decisions and the reasons behind them

Each decision in the model, with the rule or brief point behind it, and the alternatives we rejected. The full text is in [governance.md](../governance.md). Every legal position is a hypothesis for the lawyers, not legal advice. "Q" numbers point to [lawyer-questions.md](lawyer-questions.md) and the question list in governance.md.

Status values: **Decided** (agreed by the team; may still change, for example after lawyers' answers), **Hypothesis** (our position, to be tested by lawyers), **Later** (not needed for the pilot), **Calibrate** (value to be set by simulation).

## Legal vehicle and parties

| Decision | Why | Status |
| --- | --- | --- |
| Convenant as umbrella now | Fastest start, no Royal Decree, no new entity. Aanwijzingen voor convenanten (Stcrt. 2025, 34613) bind the Rijk; provinces and municipalities follow them by choice. A convenant cannot move public-law powers. | Hypothesis |
| Standard contracts under it: one service agreement (SLA) per host and guest pair, one processing agreement, one joint-controller arrangement for the routing log | Enforceable service terms; a new participant signs the same set, no new negotiation. This is our scaling path. | Hypothesis |
| Gemeenschappelijke regeling (Wgr, joint public body) only later | Only vehicle that creates a joint body. Needed only for joint hardware, staff, budget, or fiscal work on shared nodes. Rijk joining: Royal Decree (brief) or ministerial decision (Stcrt. 2025, 44020, art. 94 and 95 Wgr). | Later |
| VNG does not sign; each pilot municipality signs via its college van B&W | VNG is an association, not an administrative body, and cannot bind municipalities. VNG can own the templates. | Hypothesis |
| Minbzk and Belastingdienst are one party, the Staat | One legal person: no contract and no money between them, one settlement participant with sub-accounts. They keep one council seat each because seats follow operational roles. | Decided |

## Data and fiscal secrecy

| Decision | Why | Status |
| --- | --- | --- |
| Bijzonder never leaves the owner | Art. 67 AWR forbids disclosing fiscal data; besides a closed list of statutory exceptions, an exemption only by the Minister of Finance. Same rule for art. 9 and art. 10 AVG data. | Decided |
| Leased node exception, 5 conditions (sole tenant, owner holds admin access and keys, host only houses, encryption and verified wipe, owner-controlled access log) | Brief: the rule concerns data, not compute, if separation is real. Not in the prototype until lawyers confirm. | Q8 |
| Displacement: the owner's other work moves out, freeing its GPUs for fiscal work | Gives relief to fiscal work without any exception to art. 67 AWR. | Decided, in demo |
| Vertrouwelijk only on a dedicated MIG slice or GPU; openbaar and intern may share a batch | BIO2: tenants isolated as the data class requires; no shared cache or GPU memory for vertrouwelijk. | Decided |
| Fail closed without a data class | Starter ground rule; the router cannot apply the data table without a class. | Decided |
| No statutory basis needed for the pilot | Fiscal data does not leave its owner. A framework law on the model of the Wgs (Stb. 2024, 198) only if fiscal work ever runs on shared nodes. | Later |

## External capacity

| Decision | Why | Status |
| --- | --- | --- |
| Commercial capacity only through procurement, under the requester's own contract | Art. 2.24c Aanbestedingswet covers only contracts between contracting authorities. | Decided |
| Only openbaar and intern, only with 5 data conditions | EU only and no foreign disclosure laws, zero data retention, no training, art. 28 AVG processing agreement, BIO2 supplier terms. | Decided |
| Research facility counts as external unless run only by contracting authorities | Same test as above. The starter's fictitious research site has no zero data retention, so it gets no work. | Decided |
| GreenPT call is real, the contract is assumed | Free hackathon credits are not a procurement. Labelled as such. | Decided |

## Allocation and routing

| Decision | Why | Status |
| --- | --- | --- |
| Same queue for all: urgency, then arrival | Public bodies do not sell priority to each other. Money or credits deciding order would undermine the shared public objective required by art. 2.24c and Sambre & Biesme (C-383/21, C-384/21). | Decided |
| No bidding as in GOPACS | A bid lets price decide who goes first; no profit between public bodies. | Decided |
| Kritiek stays home; exceptions only for a missing model class and emergency mode | Each owner keeps control of its critical tasks. A capacity shortage is never a reason, so peaks are not pushed onto neighbours. The missing-model exception applies only to participants with own nodes. | Decided |
| Reserve lent only in declared windows, no availability fee | Our version of the capaciteitsbeperkingscontract (capacity limitation contract) from the brief. No fee because the reserve exists for the owner's own kritiek work anyway. | Decided |
| Pause rule instead of instant preemption | Running guest work finishes, the guest gets an estimate and a move offer after 30 minutes, and pays only executed work. Abuse is limited by declared windows, public pause statistics and quota audits. | Decided |
| Hybrid coordination: council sets rules, each gateway routes, receiving node admits | Answer to the Braess warning (FAIR-Compute): no node can be overrun. A central broker would need powers a convenant cannot give. | Decided |
| Model per task | Task type maps to a model size class; a larger model can be requested and is paid at its rate. The reason is logged. | Decided |

## Settlement and price

| Decision | Why | Status |
| --- | --- | --- |
| Exchange between participants in credits or at cost price | Assumes the art. 25h(2) Mededingingswet exception for services between administrative bodies for a public task. Second route: algemeen-belangbesluit (general interest decision) under art. 25h(5) and (6). | Q1 |
| Every money payment at cost price, never market price | Where the exception does not apply, art. 25i requires at least the integrale kostprijs (full cost price). | Decided |
| Money paid at the executor's own tariff; year-end debt at each receiving creditor's tariff | Each provider recovers at least its own full cost (art. 25i). | Decided |
| One shared cost formula incl. financing costs; inputs audited yearly | Art. 25i(3) includes financing costs. Auditdienst Rijk for the Rijk, own auditor for others. Nobody sets a price by hand. | Q7 |
| 60% utilisation norm | Idle cards are not charged to neighbours; tariff stays stable. Risk: below cost if real use is lower. | Q7 |
| No surcharge for kritiek, no discount for batch | A surcharge is a margin, a discount goes below full cost. Starter multipliers set to 1.0. | Decided |
| One credit rate per model for the whole network | One price for the requester wherever the work runs; no gain from inflated metering. A node that deviates more than 30% from the network average is reviewed by the council. | Decided |
| Money track: pay only for hours actually used, monthly invoice | No prepaid or reserved hours, no take-or-pay. | Decided |
| plafond 5% of annual turnover | Anchor by analogy: Regeling agentschappen art. 27(4)(c), equity cap 5% of average annual turnover for every baten-lastenagentschap. Fallback 0 if carry-over is rejected. | Q6 |
| ondergrens 10% of capacity opened | No legal anchor. Proportional to what a participant can repay in hours, as in mutual credit systems. | Calibrate |
| Fallback: money only between separate legal persons, gross invoices, net payment | If the exchange in kind is a taxable supply for VAT (C-230/87 Naturally Yours, C-33/93 Empire Stores) or conflicts with the Wet markt en overheid. Municipalities and provinces may reclaim VAT via the BTW-compensatiefonds. | Q1 |
| Participants with nodes both give and take | Art. 2.24c needs real cooperation; a pure seller risks the exemption. Participants without nodes: start mode, money track only. | Q4 |

## Privacy, AI Act, security, governance

| Decision | Why | Status |
| --- | --- | --- |
| Host is processor, guest is controller | Art. 28 AVG: host runs requests on the guest's instructions. | Q9 |
| Joint controllers for the routing log, one contact point for citizens | Art. 26 AVG: participants decide together on the log. | Q9 |
| Log holds metadata only, never prompts or outputs; kept at least until the year-end reconciliation | Data minimisation; retention term open. | Q9 |
| AI Act roles do not move with the GPU | The task owner stays deployer, the model provider stays provider; a compute host is neither. High-risk requests go only to nodes that keep the logs the deployer needs. Annex III duties from 2 December 2027 (omnibus); recital 59 excludes tax administrative proceedings. | Hypothesis |
| Mutual acceptance of BIO2 statements | BIO2 v1.3 is binding for most measures since the Cyberbeveiligingswet (15 August 2026). | Hypothesis |
| Two-level governance: council for rules, operations team for peaks | A council meeting twice a year cannot decide on a busy afternoon. Veto per owner on its own bijzonder data and kritiek reserve. | Decided |
| Emergency mode only for listed events, max 72 h | Under a convenant it rests on voluntary agreement, so it must be narrow and reviewed. | Q13 |
| OBDO as the last escalation step | Existing table where all layers of government meet; no new body needed. | Hypothesis |
| Tamper-evident signed, hash-chained log | Every escalation relies on the log; the starter's log is in memory and unsigned. | Described, not built |
| Fictitious roles in all data | Code of conduct: no verdicts on real organisations; real names only for the brief and the law. | Decided |

## Rejected alternatives

| Alternative | Why rejected |
| --- | --- |
| Central broker that allocates all capacity | Single point of failure, and a convenant cannot hand it the power to allocate other organisations' capacity |
| Bidding (as in GOPACS) or urgency price multipliers | Price would decide the queue; a surcharge is a margin, a discount goes below cost |
| Priority for saved credits or for the money track | Saving would beat urgency, and money would buy priority |
| Availability fee for the lent reserve | The reserve exists for the owner's own kritiek work anyway |
| Prepaid or reserved hours on the money track | Breaks pay-per-use at cost price |
| Starter's solidarity reserve (kritiek may use a busy site's reserve for any shortage) | Every peak would push urgent work onto neighbours |
| Price as a routing criterion, cheapest site first for batch | Credits cost the same everywhere, and cheapest-first can send work to a site without zero data retention |
| Metering GPU-seconds per request | Not measurable under shared batching; we meter tokens per model instead |
| Starter's 10x output token price | Benchmarks show output costs about 2 to 3 times input, see [token-table-method.md](token-table-method.md) |
| Editing the starter's root `data/` and schemas | Closed schemas: CI goes red and the starter's tests fail |
| Fiscal work on shared nodes | Art. 67 AWR; relief comes from displacement instead |
