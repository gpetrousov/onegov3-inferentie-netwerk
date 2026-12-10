# Legal vehicles for a government inference network, version 2

Version 2, 6 December 2026, with the Prototype section updated on 10 December 2026. Team PeakPool. Licence: CC BY 4.0.
>
> [!NOTE]
> This is the leading document of the submission. If any other file in this folder differs from it, this document wins. All figures are simulated, every legal position is a hypothesis for the lawyers, and all organisations in examples are fictitious roles.

We propose a convenant as the umbrella, standard contracts under it for each lending relation and for each external provider, and a joint body only later. This is a non-lawyer’s overview for the OneGov #3 challenge “Overheid Inferentie Netwerk”. It states positions so that the government lawyers can test them. It is not legal advice, and none of the arrangements below exist today.

**Contents**

- [The model on one page](#the-model-on-one-page)
- [The three vehicles side by side](#the-three-vehicles-side-by-side)
- [Who signs](#who-signs)
- [External capacity outside government](#external-capacity-outside-government)
- [Rules that apply whatever the vehicle](#rules-that-apply-whatever-the-vehicle)
- [Working choice and positions](#working-choice-and-positions)
- [Governance](#governance)
- [Alignment with the European Interoperability Framework](#alignment-with-the-european-interoperability-framework)
- [Prototype](#prototype)
- [Questions for the lawyers](#questions-for-the-lawyers)
- [Citation check](#citation-check)
- [Sources](#sources)

---

## The model on one page

Organisations in examples, configuration and the simulation are fictitious roles, as in the starter: Ministerie (fictief), Uitvoeringsorganisatie (fictief), Provincie (fictief), Gemeentelijke samenwerking (fictief) and Gemeente A/B (fictief). Real names appear only where we retell the brief or describe the law and who signs. All figures are simulated, and every legal position below is a hypothesis for the lawyers to confirm. Every legal reference was checked, and the result is in the section Citation check.

1. **Legal vehicle.** A convenant now, standard contracts under it, and a joint body only if the network grows.
2. **Routing.** Data class first (fail closed), a model size class chosen from the task type, own capacity first, then eligible network nodes, then an external provider under the requester’s own contract. Coordination is hybrid: the council sets common rules, each gateway routes itself, and the receiving node decides admission. An occupancy table shows free capacity per node, like a grid congestion map.
3. **Kritiek reserve.** Kritiek work stays at home on the owner’s reserve. The reserve is lent only for batch work inside declared windows, under the pause rule. The only exceptions are a missing model class and emergency mode.
4. **Queue.** Urgency class first, arrival order within a class. The settlement track and the credit balance never change the order.
5. **Metering.** Tokens per model, converted to credits at one network-wide rate per model, reviewed every quarter.
6. **Two tracks.** Credits are used only when both sides are on the credit track. Otherwise the work is paid in money and invoiced monthly.
7. **Cost tariff.** Every payment in money between participants is at cost price: the executor’s tariff, or for year-end debt the tariff of each creditor that receives it.
8. **Limits.** Debt above the plafond, 5% of annual turnover, is paid in money at year end. At the ondergrens, 10% of the capacity opened, further work is paid in money.
9. **Governance.** A network council with one seat per organisation sets the rules, and an operations team handles daily peaks and emergency mode.
10. **Data protection.** Bijzonder data never leaves its owner, and vertrouwelijk data only runs on a dedicated MIG slice or GPU. The owner’s intern and openbaar work moves out to the network first, which frees its own GPUs for bijzonder work.

---

## The three vehicles side by side

A convenant is the fastest start, a gemeenschappelijke regeling is the only one that creates a joint body, and a service agreement fits each actual lending of compute. The three are used in stages, not chosen between.

| Vehicle | What it is | Formal step to join | Joint body or transfer of powers? | Role in our network |
| --- | --- | --- | --- | --- |
| [Convenant](https://zoek.officielebekendmakingen.nl/stcrt-2025-34613.pdf) | A written agreement between the Rijk and other parties about public tasks or policy goals. The Aanwijzingen voor convenanten apply to convenants made under ministerial responsibility. | Each party signs for itself. The Aanwijzingen bind ministers and their organisations, not provinces or municipalities, which are only advised to follow them. | No. A convenant may not be used to get around public-law rules. | The umbrella: shared goal, data classes, priority rules, settlement method, governance and escalation. |
| [Gemeenschappelijke regeling (Wgr)](https://zoek.officielebekendmakingen.nl/stcrt-2025-44020.pdf) | Public-law cooperation that can set up a separate public body with its own board and budget. | The challenge brief says Rijk participation needs a Royal Decree. A December 2025 example shows a minister joining by ministerial decision, citing art. 94 and 95 Wgr. This needs a lawyer’s answer. | Yes. It is the only option that creates a joint legal entity, for example one that buys GPUs. | Not for the pilot. Only when the network gets its own hardware, staff or budget. |
| Dienstverleningsovereenkomst (service agreement with SLA) | A contract in which one organisation delivers compute capacity to another. | Signed by the two parties. No public-law step. | No. | One standard template for every host and guest pair, so that joining does not mean new negotiations. |

The network has four roles, as in the challenge: Minbzk, the Belastingdienst, the province and municipalities. The legal parties are different: the Staat, which covers both Minbzk and the Belastingdienst, the province, and each pilot municipality separately. With two pilot municipalities that makes four parties and up to six bilateral pairs, and with three it makes five parties and up to ten pairs. Between Minbzk and the Belastingdienst there is no contract, because they are one legal person. They use an internal arrangement within the Staat under the same rules, without money settlement. A single template signed by everyone, with the convenant as the shared basis, keeps this manageable.

---

## Who signs

VNG cannot sign on behalf of municipalities. VNG is an association, not an administrative body, and it has no power to bind a municipality to a convenant or a contract. Each municipality that joins signs for itself.

| Participant | Signs as | Note |
| --- | --- | --- |
| Minbzk (Ministerie van Binnenlandse Zaken en Koninkrijksrelaties) | The minister, or an official with a mandate | Bound by the Aanwijzingen voor convenanten. |
| Belastingdienst | Through the Minister of Finance, as part of that ministry | Signs for the capacity it offers and for the non-fiscal work it sends to others. Its own fiscal workloads follow the art. 67 AWR position below. |
| Provincie Zuid-Holland | Gedeputeerde Staten | Not bound by the Aanwijzingen, but follows them by choice. |
| Pilot municipalities | Each college van B&W separately | We propose two or three pilot municipalities. |
| VNG | Facilitator and template owner, not a party for the municipalities | VNG can draft the standard texts and invite more municipalities to sign later. |

This also gives the scaling path the jury asks for. A new municipality signs the same convenant and the same templates, without a new negotiation.

---

## External capacity outside government

Capacity bought from a commercial provider falls outside the public-public exemption and needs a normal procurement. The challenge asks for an optimal mix of capacity inside and outside government, so the network needs this second layer with its own legal basis.

### Legal basis

Art. 2.24c Aanbestedingswet only covers contracts between contracting authorities. A commercial provider, including an EU provider such as the hackathon partner GreenPT, is not one. Its capacity is bought through a tender or through an existing framework agreement of one of the participants. The challenge brief points to joint purchasing by several government layers as a way to get scale and control.

### Who buys

One participant buys as lead buyer for the others, or each participant buys for itself. A joint purchase needs a separate agreement between the buyers. That agreement is a lawyer question, but it should not wait for a gemeenschappelijke regeling.

### Research facilities

A shared research facility, such as the AI factory in Groningen, is treated as an external provider unless it is run only by contracting authorities. Only openbaar and intern batch work may go there, and only with the five data conditions. The starter checks contract terms only for commercial sites, and our configuration checks them for research sites too. The starter’s fictitious research site has no zero data retention, so it gets no work in our runs. In a test run of the starter’s peak scenario without that site, the starter's impact number stayed the same.

### Data conditions in every external contract

The router may send a request to an external provider only if that provider’s contract meets all of these:

1. Processing and storage only in the EU, by a provider that is not subject to foreign laws that can force disclosure. Whether a given provider meets this needs checking per provider.
2. Zero data retention: prompts and outputs are not stored after the response.
3. No use of prompts or outputs for training or improving models.
4. A processing agreement under art. 28 AVG when personal data could be involved.
5. BIO2 requirements for suppliers, a right to audit, and incident reporting within an agreed time.

### Which data may go outside

We propose a fixed rule in the routing configuration, so that it can be tested and audited.

| Data class | Own organisation | Other participant | External provider | Sharing a GPU with other organisations |
| --- | --- | --- | --- | --- |
| openbaar | Yes | Yes | Yes, only with all five data conditions | Shared batching allowed |
| intern | Yes | Yes | Yes, only with all five data conditions | Shared batching allowed |
| vertrouwelijk | Yes | Yes, with a processing agreement | No | No: only a dedicated MIG slice (hardware-isolated part of a GPU) or a dedicated GPU |
| bijzonder (for example fiscal data) | Yes | Only a leased node under the owner’s control (see art. 67 AWR) | Never | Never: the data does not leave the owner organisation’s control |

Bijzonder covers fiscal data under art. 67 AWR, special categories of personal data under art. 9 AVG and criminal data under art. 10 AVG, for example in the social domain of municipalities. The same rule applies to all of them. The leased node exception is proposed only for fiscal data.

A request without a data class is refused. This is the fail-closed rule.

Free hackathon credits are not a procurement. If the prototype calls GreenPT, the call itself is real and uses free hackathon credits, but the procurement contract and the five data conditions are assumed. We label the step exactly that way.

---

## Rules that apply whatever the vehicle

The brief’s legal annex names five areas of law. Each one below ends with the position we take into the hackathon.

### Fiscal secrecy, art. 67 AWR

Art. 67 AWR forbids disclosing fiscal data, with a closed list of exceptions in paragraphs 2 and 3. An incidental exemption is [decided by the Minister of Finance, not by the Belastingdienst](https://www.inview.nl/document/id04cb9c08e1bd4266b438f63e6910a195). The brief’s first exploration says the rule mainly concerns data, not compute, if the technical separation is real.

> [!IMPORTANT]
> **Our position.** Fiscal requests never run on capacity controlled by another organisation. The one exception we propose to test is a leased node: hardware that stands at another participant but is leased exclusively to the Belastingdienst for an agreed period. It only counts if all of these hold:

1. The node serves no other tenant during the lease.
2. The Belastingdienst holds the administrator access and the encryption keys. The host’s staff have no logical access.
3. The host only provides housing: power, cooling, rack space and physical security.
4. Data is encrypted in transit and at rest, and the node is wiped in a verifiable way when the lease ends.
5. Every access is logged in a log the Belastingdienst controls.

Until the lawyers confirm this, the prototype runs bijzonder work only on its owner’s own nodes. The switch for a leased node exists in the configuration and stays off. The main relief for the Belastingdienst comes from a step that needs no exception: it moves its own intern and openbaar work to other participants, which frees its own GPUs for fiscal work.

### Procurement, art. 2.24c Aanbestedingswet

Art. 2.24c implements [art. 12(4) of Directive 2014/24/EU](https://www.legislation.gov.uk/eudr/2014/24/article/12/adopted). A contract only between contracting authorities falls outside procurement law if three conditions all hold. The contract sets up real cooperation to deliver public services with shared objectives. The cooperation is governed only by public-interest considerations. Each participant performs less than 20% of the activities concerned on the open market. In [Sambre & Biesme (joined cases C-383/21 and C-384/21)](https://www.vbk.nl/en/legalupdate/when-does-cooperation-between-contracting-authorities-qualify-exception-obligation) the EU Court held that the objectives must be common to all participants. Objectives that are only those of the other parties are not enough.

> [!IMPORTANT]
> **Our position.** The convenant states one shared objective that every participant pursues itself: using scarce public GPU capacity together for public tasks. Participants with their own nodes both give and take capacity over the year. A participant that only sells hours is a risk for the exemption. This includes a participant with its own nodes on the money track that mostly gives capacity and rarely takes it. Participants without their own nodes, which only take capacity and pay for it, are an open question for the lawyers under art. 2.24c. The 20% limit means that no participant may sell more than a small share of its GPU capacity to the market.

### Wet markt en overheid, art. 25h Mededingingswet

Art. 25h(2) Mededingingswet excludes goods and services that administrative bodies supply to other administrative bodies for a public-law task from the market and government rules. Those rules include charging at least the full cost price. A bill to amend these rules (35985) was [passed by the Tweede Kamer on 13 October 2026](https://www.eerstekamer.nl/wetsvoorstel/35985_aanpassing_bepalingen_over). The Eerste Kamer has not yet debated it. Its committee is waiting for the government’s reply to its report of 17 November 2026. If adopted, the [amended law is planned to take effect on 1 July 2027](https://www.rijksoverheid.nl/actueel/nieuws/2026/10/13/tweede-kamer-voor-aanpassing-wet-die-eerlijke-concurrentie-mkb-en-overheid-regelt). According to [Dirkzwager](https://www.dirkzwager.nl/kennis/artikelen/strengere-regels-overheden-ondernemingsactiviteiten), the bill tightens the rules overall. It widens the exception only to authorities in the Caribbean parts of the Kingdom and in other states.

> [!IMPORTANT]
> **Our position.** We assume that exchange between participants for public tasks falls under the art. 25h(2) exception, so that settlement in credits or at cost price would be allowed. This is a hypothesis, and it is the first question for the lawyers. A second route is an algemeen-belangbesluit (general interest decision) under art. 25h(5) and (6): the gemeenteraad for a municipality, Provinciale Staten for the province or the minister for the Rijk decides that the activity serves the general interest, and then the cost-price rule does not apply. That route needs a formal public decision by each participant, and it does not solve VAT or procurement. Where the exception does not apply, art. 25i requires at least the integrale kostprijs (full cost price), which the executor’s cost tariff covers. Selling spare capacity to companies would fall under the market rules, and the network does not do that.

### Privacy, AVG

When a host runs a guest’s request on the guest’s instructions, the host is a processor and the guest is the controller (art. 28 AVG). The routing log and the shared network metadata are different. The participants decide together why and how these are processed, so they are likely joint controllers under art. 26 AVG, which is the area the annex names.

> [!IMPORTANT]
> **Our position.** A standard processing agreement per host and guest pair, plus one joint-controller arrangement for the routing log. That arrangement names one contact point for citizens, so that nobody is sent from one participant to the next after an incident. The routing log holds metadata only: request id, organisations, data class, urgency class, model, token counts, site and the reason for the decision. It never holds prompts or outputs. Entries are kept at least until the year-end reconciliation is approved, and the exact retention term is a question for the lawyers. The routing rules themselves are published, for example in the Algoritmeregister.

### A statutory basis on the model of the Wgs

The annex asks whether fiscal data would need its own statutory basis, along the lines of the [Wet gegevensverwerking door samenwerkingsverbanden](https://www.rijksoverheid.nl/actueel/nieuws/2024/12/04/inwerkingtreding-wet-gegevensverwerking-door-samenwerkingsverbanden) (Stb. 2024, 198, in force since 1 March 2025). The Wgs sets conditions and safeguards for data processing in four named partnerships, such as the RIEC’s and iCOV. It shows what a framework law for our network could look like: named participants, named purposes, safeguards and supervision in the law itself.

> [!IMPORTANT]
> **Our position.** The pilot does not need such a law, because fiscal data does not leave the Belastingdienst. A framework law becomes necessary only if fiscal workloads are ever meant to run on shared nodes. A proposal for one is part of our result.

### EU AI Act

The AI Act ([Regulation (EU) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng/xhtml)) splits duties between the provider of an AI system and the deployer that uses it. Running a request on another participant’s GPU does not change those roles. The organisation that owns the task stays the deployer, and the model’s provider stays the provider. A host that only supplies compute is neither, unless it offers the model as its own service.

The digital omnibus [entered into force on 27 July 2026](https://www.lewissilkin.com/insights/2026/07/27/the-digital-omnibus-on-ai-enters-into-force-today-102nedo). It moved the high-risk obligations for Annex III systems, including law enforcement and access to public services, to 2 December 2027. Recital 59 of the AI Act itself, not of the omnibus, says that AI systems used by tax and customs authorities in administrative proceedings should not be classified as high-risk law enforcement systems. Other enforcement tasks may still be high-risk.

> [!IMPORTANT]
> **Our position.** A request that belongs to a high-risk use carries a label, and the router only sends it to nodes that keep the logs the deployer needs. This filter is described, not built. The host’s contract obliges it to hand over those logs. The deployer stays responsible for human oversight and, as a public body, for the fundamental rights impact assessment. The network does not take over any of these duties.

### Security, BIO2

[BIO2 version 1.3](https://www.nldigitalgovernment.nl/news/bio2-version-1-3-for-all-government-tiers/) is the security baseline for central government, provinces, municipalities and water boards. Since the Cyberbeveiligingswet took effect on 15 August 2026, a ministerial regulation makes most BIO2 measures for network and information systems legally binding.

> [!IMPORTANT]
> **Our position.** Every node in the network meets BIO2, and participants accept each other’s BIO2 statements instead of auditing each other separately. Shared, multi-tenant nodes add four rules: tenants are isolated from each other as their data class requires, cache and GPU memory are never shared for vertrouwelijk data (bijzonder data does not reach shared nodes at all), while openbaar and intern requests of several organisations may share one batch on one model (see the data class table), each organisation’s data is encrypted with its own keys in transit and at rest, and the router checks a node’s security level before it sends a request there.

#### Security measures between organisations

The network assumes zero trust between organisations: no gateway trusts another one because it sits inside government. The measures below follow from BIO2 and from the rules above.

| Measure | Status in the prototype |
| --- | --- |
| A request without a valid data class is refused (fail closed) | Built |
| Bijzonder data never leaves its owner | Built |
| Vertrouwelijk work goes only to a node with a dedicated GPU and a processing agreement | Built as a routing check. The MIG slice itself is described, not built |
| A node admits guest work only within the capacity it opened to the network | Built |
| The log line holds metadata only: organisations, node ids, data class, model, token counts and credits. It never holds the prompt, the output or a server address | Built |
| Gateways authenticate each other with mutual TLS, sign every request and accept only participants on the allow-list from the participant register | Described, not built |
| Each log entry is encrypted for the two parties to the request, signed by both and chained by hash | Described, not built |
| Guest work runs isolated from the host’s own work, on a dedicated slice or in its own container | Described, not built |
| Keys are kept in an HSM (hardware security module), with rotation and revocation | Described, not built |
| Access to the log is role-based, so each person sees only what their role needs | Described, not built |
| BIO2 audit and incident reporting, as in the external data conditions above | Described, not built |
| In emergency mode the operations team can disconnect a breached node from the network | Described, not built |

---

## Working choice and positions

We propose four layers: a convenant now, standard contracts under it, external contracts beside it, and a joint body or framework law only when the network grows.

1. **Convenant under the governance of the GDI (Generieke Digitale Infrastructuur, the government’s shared digital infrastructure).** It records the shared objective, the data classes and where each may run, the priority classes, the settlement method and the governance. It needs no Royal Decree and can start as a pilot.
2. **Standard connection terms.** One service agreement template for every host and guest pair, one processing agreement template, and one joint-controller arrangement for the routing log. Every new participant signs the same set.
3. **External contracts.** Bought through procurement, with the five data conditions above. Only openbaar and intern data may go there.
4. **Later: a gemeenschappelijke regeling or a framework law.** Only when the network buys hardware together, needs its own staff and budget, or wants fiscal work on shared nodes.

### Allocation

The queue is fixed in advance by importance and urgency only, and it is the same for every participant. Three priority classes decide who goes first when capacity is short: kritiek (critical), interactief (interactive) and batch. Within one class, requests are served in order of arrival. The settlement track a participant uses and the size of its credit balance never change its place in the queue. Credits are only a way to settle, not a way to buy priority.

#### Kritiek work stays at home

Each organisation handles its own kritiek work on its own capacity, from a reserve it keeps for that purpose. There are two exceptions: a missing model class (below) and emergency mode (see Governance). Bijzonder data never leaves the owner in any case, except to a leased node under the owner’s control, if the lawyers confirm it (see art. 67 AWR). The network is mainly for batch and interactief work.

#### Exception for a missing model

If an organisation has no model of the class that its kritiek task needs on its own nodes, the task may run on a node of another organisation, including one of the same legal person. There it is served after the host’s own kritiek work, within at most 10% of the host’s capacity, and it counts against the requester’s kritiek quota. The prototype builds the exception and the 10% cap. The quota is not set yet, so the prototype does not enforce it. A shortage of capacity is never a reason for this exception. The work is settled like any other work. The 10% is a proposal to test, and the network council sets it. The exception applies to participants with their own nodes. Municipalities in start mode keep their kritiek work outside the network, as described below.

#### Municipalities without GPUs

The goal is that municipalities without their own GPUs join collectively through a shared body with a common node, for example a gemeenschappelijke regeling of several municipalities. VNG is not that body, because it does not sign for municipalities. Until then they take part in a start mode: money track only, and their kritiek work stays outside the network. In the prototype the gateway refuses a kritiek request from a participant without its own nodes, with that reason.

#### Lending the reserve

In quiet times an owner may lend its reserve to other participants, for batch work only. It does so only inside reserve windows that it declares in advance, for example 22:00 to 06:00 and weekends. Outside those windows the reserve is not lent. The guest pays only for work actually executed, under the normal settlement rules. There is no separate fee for keeping the reserve available, because the reserve exists for the owner’s own kritiek work and the network only uses its idle hours. This is our version of the capaciteitsbeperkingscontract (capacity limitation contract) that the brief cites: the owner declares in advance when its reserve is free. Unlike that contract, it carries no fee, because the reserve exists for the owner’s own kritiek work. The prototype builds this as an admission check at the receiving node, with the reserve windows in `rules/nodes.yaml`.

#### Pause rule

Described, not built. When the owner’s own kritiek work arrives on a lent reserve:

1. The node stops accepting new guest requests and finishes the ones already running. This takes seconds, and no work is lost.
2. The guest is told at once what is done, what remains and an estimated resume time. The estimate is never a promise.
3. If the pause lasts longer than a threshold, for example 30 minutes, the router offers to move the remaining work to another free node.
4. The guest pays only for work that was actually executed.

#### Rules against abuse of the pause

- Each node’s pause statistics are public, taken from the signed log. The router uses them as a routing criterion, so nodes that pause often get guest work last.
- Kritiek labels fall under a quota per participant, because a kritiek label pauses guests and the quota prevents false labels. The labels are audited by the same internal audit that checks the tariff: the Auditdienst Rijk for the Rijk, and the participant’s own auditor for the others. If a node pauses more often than a threshold, for example 5 times a month, the network council reviews it. This threshold is not validated and will be calibrated in the simulation. The network council sets both pause thresholds, 30 minutes and 5 pauses a month, and a change to them is approved by two operators from different organisations. In the prototype only the tie-break is built, on a simulated pause count per node in `rules/nodes.yaml`. The quota, the audit and the review are described, not built.

A request only moves to another site if the gain is above a minimum, which prevents the herd effect the brief warns about. The exact thresholds sit in the routing configuration, not in the convenant, so that they can change without new signatures.

#### No bidding

The network does not use bids as in GOPACS. A bid would let price decide who goes first, while the queue is the same for every participant, and public bodies do not sell capacity to each other for profit.

### How a request is routed

Each request goes through the same seven steps. The router at the requesting organisation runs them in this order.

1. **Data class.** Every request carries a data class label. A request without one is refused (fail closed).
2. **Model for the task.** The requester gives a task type. A table in the routing configuration maps each task type to a model size class, and the router uses that class and logs the reason. A requester may ask for a larger model and then pays the credit rate of that model. This request for a larger model is described, not built: the prototype always uses the class from the table. The table is part of the routing configuration and changes like a threshold.
3. **Own capacity first.** The internal gateway tries the organisation’s own capacity first.
4. **Eligible network nodes.** Only if there is no room at home, or the expected wait is too long, the external gateway looks at other participants. A node is eligible only if it fits the data class: bijzonder stays at home, except on a leased node under the owner’s control if the lawyers confirm it, and vertrouwelijk only runs on a dedicated MIG slice or GPU. The node must also have the required security level, an open reserve window if the capacity is a lent reserve, and the requested model. Kritiek work stays at home, except when the requester has no model of the needed class, or in emergency mode.
5. **Choice of node.** Among eligible nodes the router picks the earliest expected completion. A request only moves if the gain is above a minimum per task class. We propose 2 seconds for interactief and 10 minutes for batch work, and both values are proposals to test. Kritiek work only reaches this step under the exception for a missing model, so its minimum gain is 0 seconds. This minimum gain plays the role of the toll on switching that the brief cites from FAIR-Compute. Pause statistics only break ties. Price is not a selection criterion, because the requester pays one network rate in credits wherever the work runs. A participant that pays in money can set a maximum price as a filter. The prototype builds the filter in the router; the gateways do not take a maximum price yet. The starter routes batch work to the cheapest site, so in our configuration the batch tier uses the objective time instead of cost. The minimum gain is not our main protection against overload. Admission control at the receiving node is: a node takes work only within the capacity it opened to the network. The minimum gain only has to stop needless moves, so it can stay small.
6. **Slot confirmation.** The gateway confirms a slot with the receiving node before it sends the request. The node accepts work only within the capacity it opened to the network and within its reserve windows (admission control). So that this adds no delay to interactief work, nodes publish capacity slots in advance and gateways claim them. Publishing slots in advance is described, not built. The prototype builds the claim as a simple yes or no from the receiving node (`peakpool/router/slot_claim.py`); over HTTP the receiving gateway re-checks its own rules and answers yes or no. A no sends the request to the next eligible node. External providers are not claimed, and we assume they always have capacity.
7. **No room in the network.** An external commercial provider is used only under the requesting organisation’s own procurement contract and decision, only for openbaar and intern data, and only with the five data conditions. Otherwise the request waits in the home queue. It is never dropped.

**Displacement.** Each time the clock moves, the requesting gateway takes its owner’s queued intern and openbaar work out of the home queue and routes it again from step 3. Vertrouwelijk and bijzonder work keep their place, and running work never moves. Work that moves out frees the owner’s own GPUs for work that may not leave. The log line of moved work says “moved out of the home queue (displacement)”. This is built.

At the receiving node, the queue follows the allocation rule: urgency class first, and arrival order within a class. In the prototype the receiving node keeps no queue for guest work: it admits a guest at once or says no. A queue for guests is described, not built. Every routing decision goes into the signed log with its reason: the destination, why it was chosen and which nodes were rejected. The prototype writes this log line, but signing is described, not built.

| Data the router needs | From |
| --- | --- |
| Data class, urgency class, task type or a requested larger model, estimated tokens, and for the money track an optional maximum price. The requesting organisation is set by its own gateway, never by the client | The requester |
| Models hosted, data classes and urgency classes it accepts from others, dedicated MIG slices available, properties such as EU jurisdiction, zero data retention and no training, capacity opened to the network and published slots, reserve windows, security level, cost tariff and pause statistics | Each node |

Coordination is hybrid. The network council sets the common rules, each gateway routes its own requests, and the receiving node decides admission within the capacity it opened. This is our answer to the Braess warning in the brief: no single node can be overrun by everyone choosing the same fastest route, and the local users of the receiving node stay protected.

#### Occupancy view

The brief asks for visibility of GPU use per location, as grid operators show grid congestion. Every node already publishes its status for slot booking, so one shared table shows it per node: free capacity, capacity opened to the network, whether a reserve window is open, and queue length. The table reads the same data the router uses, so what people see and what the router decides cannot differ. This is built: `python -m peakpool.occupancy` prints the table. External providers are not in it, because we assume they always have capacity.

#### Scheduling batch work

A batch request that does not need to run now can be booked into a slot in the next open reserve window, for example the window of the Provincie (fictief) that opens at 22:00, instead of waiting in the home queue. Described, not built.

### Settlement

#### Unit

One credit is one normalised GPU-hour on a reference GPU, an NVIDIA H100. Other hardware converts at a fixed rate per card type. As a simulated starting value, one hour on an NVIDIA A100 counts as 0.67 normalised H100-hour, taken from SURF’s accounting weights (128 against 192 SBU, system billing units, per hour). This is likely too high for inference, because the A100 has no FP8 support (an 8-bit number format that speeds up inference). The rate is used for three things: the capacity a participant opens to the network, which is the base for ondergrens, the cost tariff per normalised GPU-hour, and the normalisation of measured GPU time in the quarterly review of the token table.

A participant earns credits only for work it actually executed for another participant, and both gateways sign each entry in the shared log. The requester’s gateway counts the tokens itself, and an entry is signed only when both counts match. In the prototype both gateways estimate the tokens the same way, and comparing the counts and signing are described, not built. Each log entry also records the energy used, from the node’s kWh per GPU-hour, so usage is reported in capacity, time and power, as the brief asks. A node hit by grid congestion lowers the capacity it opens to the network, and admission control does the rest.

#### Metering in tokens

Under shared batching, many requests run on one GPU at the same time, so the GPU-seconds of a single request cannot be measured. Each node therefore meters tokens per model, and a fixed table converts tokens to credits. The values below are simulated. They come from published H100 benchmarks multiplied by 3 for realistic serving, and that multiplier is our own estimate within a range of 2 to 5.

| Model size | Credits per 1M input tokens | Credits per 1M output tokens |
| --- | --- | --- |
| Small, about 8B parameters | 0.012 | 0.04 |
| Medium, about 24B parameters | 0.04 | 0.10 |
| Large, about 70B parameters | 0.12 | 0.26 |
| Embedding model | 0.001 | none |

The medium row is interpolated between 8B and 70B, not measured. The embedding rate is a rough estimate, and it has little effect on the totals.

<a id="how-the-table-is-calculated-and-why-this-method"></a>

<details>
<summary><b>How the table is calculated, and why this method</b> (click to open)</summary>


We count usage in normalised GPU-hours because that is how existing shared compute is already accounted for. SURF, the Dutch education and research ICT cooperative, bills its Snellius supercomputer in one normalised unit, the System Billing Unit (SBU). One hour on an A100 GPU costs 128 SBU and one hour on an H100 costs 192 SBU, so different hardware is converted into one unit with fixed weights. NWO even allocates its compute grants in SBU rather than in money. We take over this idea of one unit with fixed weights, and we choose the H100 as the reference card. SURF does not publish how its weights are set, so we derive ours from public benchmarks instead.

We do not measure GPU-seconds per request, because that is impossible on a shared node. With continuous batching, one GPU serves many requests from different organisations at the same moment, so the time cannot be split per request. Tokens per model can be counted exactly for every request. The table therefore converts tokens into GPU-hours.

The conversion follows five steps:

1\. **Start from published throughput.** NVIDIA’s TensorRT-LLM benchmarks give the maximum tokens per second on H100 cards for Llama 3.1 8B (one card) and Llama 3.1 70B (two cards), in FP8, for several mixes of input and output length.

2\. **Split input and output cost.** From two contrasting benchmark cases, many inputs with few outputs and the reverse, we solve two equations for the GPU time per input token and per output token. For the 8B model this gives about 15 microseconds per input token and 46 per output token. A third benchmark case, not used in the fit, is predicted within 10%.

3\. **Convert to GPU-hours per 1M tokens.** Multiply by one million and divide by 3,600 seconds.

4\. **Add a utilisation multiplier of 3.** Benchmarks run a card at full load with ideal batches. Real traffic arrives unevenly, interactive work limits batch size, and many nodes will run in BF16 instead of FP8. The multiplier is our own estimate, inside a plausible range of 2 to 5, and it is the same for every model.

5\. **Round, and check against market prices.** Embeddings come from a Runpod benchmark of bge-m3 on an H100. The medium class is interpolated between 8B and 70B, with a cross-check against a Fujitsu benchmark of Mistral Small 24B on a different card.

| Model class | Benchmark source | Benchmark, H100-hours per 1M tokens (input / output) | After multiplier 3, credits per 1M tokens (input / output) |
| --- | --- | --- | --- |
| Small, about 8B | Llama 3.1 8B, FP8, 1 H100, NVIDIA | 0.004 / 0.013 | 0.012 / 0.04 |
| Medium, about 24B | Interpolated, Fujitsu cross-check | 0.013 / 0.035 | 0.04 / 0.10 |
| Large, about 70B | Llama 3.1 70B, FP8, 2 H100, NVIDIA | 0.039 / 0.088 | 0.12 / 0.26 |
| Embedding | bge-m3, 1 H100, Runpod | 0.0004 / none | 0.001 / none |

</details>

<a id="why-output-costs-only-2-to-3-times-as-much-as-input"></a>

<details>
<summary><b>Why output costs only 2 to 3 times as much as input</b> (click to open)</summary>


Commercial APIs often price output tokens at 5 to 10 times input. That is a pricing decision, not the physics of the card. The benchmarks show that on an H100 an output token costs about 2 to 3 times an input token, and our table follows the card.

</details>

<a id="worked-example"></a>

<details>
<summary><b>Worked example</b> (click to open)</summary>


A municipality summarises a batch of documents on a large model: 20 million input tokens and 2 million output tokens.

• Credits: 20 × 0.12 + 2 × 0.26 = 2.92 credits, so about 2.9 normalised H100-hours.

• In euros, at SURF’s published H100 rate of about 3.26 euro per hour (192 SBU at 17 euro per 1,000 SBU, 2027 rate, excluding VAT, our own conversion), that is about 9.50 euro. At a commercial EU price of 0.90 euro per 1M tokens (Scaleway) the same job costs about 19.80 euro. A cost price below the commercial price is what we expect, because the commercial price includes margin, idle time and reserve.

In the network, the euro amount comes from the executor’s own cost tariff, not from SURF’s rate. SURF is only used here as a reference point.

</details>

> [!WARNING]
> **Weak points**
>
> The multiplier of 3 is an estimate, and all table values move with it. NVIDIA’s figures may count only output tokens in the throughput, and we checked this only against the card’s physical limits. Requests with very long inputs, 5,000 tokens or more, cost about 45% more per token than the table assumes. The quarterly review replaces the benchmark-based values with measured network data, so these errors shrink over time. All values are simulated and labelled that way.

#### Link to the starter data

In the prototype, the reference GPU of the starter data counts as an H100. The starter’s fictitious GPU-seconds per model still drive the load in the simulator, so that results stay comparable with its published runs. Our table is used only for credits and money. Our size classes map to the starter’s model classes: small to klein, medium to middel, large to groot, embedding to embedding. The starter assumes output tokens cost ten times input tokens. We follow the benchmarks, which show two to three times.

#### Quarterly review of the table

Each node reports, per model, its total GPU time and total tokens for the quarter from the signed log. This is measurable at node level even under shared batching. The new factor is the network average of measured GPU-hours per 1M tokens. The input and output rates of a model are both scaled by this same factor, so their ratio stays as in the benchmarks. A factor changes by at most 20% per quarter, is published by the operations team one month before it takes effect, and is approved by the network council in a written procedure without a meeting. Council members have two weeks to object, and the new table takes effect unless a majority of the seats objects. The 20% limit, the one-month notice and the two weeks are proposals to test. A new model gets the provisional factor of the nearest size class until a full quarter of data exists. The review is described, not built: the prototype uses the table as configuration.

#### One rate per model for the whole network

A request costs the same number of credits wherever the router sends it. This gives the requester one predictable price and removes the incentive to inflate a node’s own metering. If a node deviates systematically by more than 30% from the network average, the network council investigates whether the node is inefficient or its metering is suspect. The 30% threshold is a proposal.

#### Two settlement tracks

Each participant chooses a track for a year at a time.

- **Credit track**, for participants that regularly both give and take capacity. Balances are shown monthly. The sum of all balances is always zero, and nobody issues credits.
- **Money track**, for participants that rarely take capacity or have no GPUs of their own. They pay only for hours actually used, invoiced at the end of each month. There are no prepaid or reserved hours and no take-or-pay.

#### Deals across tracks

Credits are used only when both sides are on the credit track. If at least one side is on the money track, the deal is settled in money at the executor’s cost tariff, on the monthly invoice. This holds in both directions: a credit-track executor working for a money-track participant receives only money, and so does a money-track executor working for a credit-track participant. The deal is recorded in the signed log for accounting, audit and the tariff reconciliation, but it is not booked in credit balances, so the sum of all balances stays zero.

#### The Staat is one participant

Minbzk and the Belastingdienst are one legal person, so for settlement the Staat has one track, one balance, one ondergrens and one plafond. Work between Minbzk and the Belastingdienst is internal and does not change the Staat’s balance. Both keep sub-accounts in the log as management information only. The rule for deals across tracks, the rule at the negative balance limit and the year-end rule apply to the Staat as a whole.

#### Cost tariff

Every payment in money between network participants is at cost price, never at a market price. External providers are paid their own price (see below). All participants use one shared formula for the integrale kostprijs (full cost price) per normalised GPU-hour. It covers depreciation of the GPUs over 4 to 5 years, electricity and cooling, data centre space, staff, licences, an overhead share and financing costs at normal market rates, as art. 25i(3) Mededingingswet requires. Each participant enters its own input figures once a year in a shared participant register, and the formula computes its tariff, so nobody sets a price by hand.

The formula assumes a fixed utilisation norm, for example 60%: the tariff is the yearly cost divided by 60% of the available hours. The norm stops an organisation from passing the cost of its idle cards on to its neighbours, and it keeps the tariff stable during the year. Risk: if real utilisation stays below 60%, the tariff may fall below the full cost price, which is a question under art. 25i. An internal audit checks the inputs every year: the Auditdienst Rijk for the Rijk, and the participant’s own auditor for provinces and municipalities. At year end the tariff is reconciled with the hours actually sold according to the signed log, and next year’s tariff takes in the actual costs of the past year, but the 60% norm stays.

If actual utilisation was below the norm, the operations team reports it to the council. This reconciliation only corrects next year’s tariff, not the current one. There is no surcharge or discount per urgency class. A discount for batch work would set the price below the full cost price, and a surcharge for kritiek work would be a margin. In our configuration every price\_multiplier of the starter is set to 1.0.

#### Which tariff applies

Credits use the single network rate per model. Every payment in money is based on the cost tariff of the nodes that executed the work. The money track and the fallback below use the executor’s own tariff. Debt above the cap is paid at the tariff of each creditor that receives a share of it (see the year-end rule). Each provider thus recovers at least its own integrale kostprijs (full cost price), which art. 25i Mededingingswet requires where the exception of art. 25h(2) does not apply. The router shows the price before it sends a request, and a requester can set a maximum price as a routing filter. Showing the price is described, not built.

#### Negative balance limit

A parameter `ondergrens` (lower limit) caps how far a participant’s credit balance may go below zero. The default is 10% of the capacity the participant opened to the network in a quarter, recalculated every quarter. The prototype computes it once, because it simulates a single day. A participant at the limit can still use the network for batch and interactief work, but that work is paid in money at the executor’s cost tariff on the monthly invoice, as on the money track, so the credit balance never goes below the limit. A request that crosses the limit midway is billed entirely in money. Once the participant gives capacity and its balance is back above the limit, it uses credits again. Kritiek work is not affected, because it runs on the participant’s own reserve. Kritiek work under the exception for a missing model is treated like other work at the limit. An example with simulated numbers: with a limit of −200 credits, a participant at −200 uses 50 more hours, which are invoiced in money.

When it later gives 120 hours, its balance rises to −80, and it pays in credits again. There is no direct anchor for 10%. It is not tied to the year-end `plafond`, which uses annual turnover as its base. The limit stays based on the capacity a participant opened, because that measures its ability to repay in hours, and it is proportional to what each participant contributes, as in mutual credit systems. The monthly euro statement shows each participant’s exposure. Weak point: the value is not tested against a real demand shape, and a long peak such as a filing season of the Uitvoeringsorganisatie (fictief) may exceed it. A simulated year can calibrate it (see Calibrating the year-end cap).

#### Year-end rule

One rule with a parameter `plafond` (cap), expressed as a percentage of the participant’s annual turnover in the network, which is the hours it gave plus the hours it received in that year. This base matches the agentschap analogy in Calibrating the year-end cap. The cap limits debt only. A debt up to the cap carries over to the next year. The part of each debtor’s debt above the cap is split among the participants with a positive balance, pro rata to their balance. The debtor pays each portion in money at the cost tariff of the creditor that receives it, and the creditors’ balances are reduced by the same number of hours. Each creditor thus receives at least its own integrale kostprijs, as art. 25i requires, and the money balances exactly.

The debtor pays a mix of the creditors’ tariffs. This is a small departure from the executor’s tariff, because in a yearly net balance the executor of each hour can no longer be identified. The sum of all balances stays zero. A creditor may stay above the cap. This is safe, because the total of positive balances always equals the total of negative balances, and every negative balance is bounded by `ondergrens` (lower limit). The default cap is 5%. The fallback is a cap of 0, which settles all debt in money and brings every balance back to zero, in case the lawyers reject carry-over. Both values are anchors until a simulated year calibrates them (see Calibrating the year-end cap). The prototype builds the rule as a function, which `settle()` does not call yet.

#### Leaving the network

A participant that leaves settles its whole credit balance in money at cost price, as with a plafond of 0. The prototype settles only a leaving debtor. Who pays out a leaving creditor is still open. A node that stops publishing its status is no longer eligible, so the rest of the network keeps working.

#### Monthly euro statement

Each participant gets a monthly statement from the signed log. Hours received are shown as cost and hours given as income, valued at the executor’s cost tariff. For deals in credits no money moves, but the exchange becomes visible in the accounts. The money track, deals across tracks and work at the negative balance limit are invoiced monthly. Only debt above the plafond is settled in money once a year by default, or quarterly if the lawyers find a monthly statement not enough for the Rijk.

#### Fallback if the exchange in kind is not allowed

A cap of 0 does not solve the question of the exchange in kind, because it only settles the net balance. The gross exchange of hours during the year stays an exchange in kind. If the lawyers rule that this exchange is subject to VAT or conflicts with the Wet markt en overheid, the fallback is:

- Money settlement only between separate legal persons. Inside the Rijk, where Minbzk and the Belastingdienst are one legal person, credits stay and no money moves.
- The credit stays the unit of account. The log, the token metering, the table and the queue do not change. Because every hour between separate legal persons is invoiced monthly, no credit balance builds up between them, so the choice of track, the plafond and the ondergrens no longer apply. Minbzk and the Belastingdienst keep their sub-accounts in credits as management information.
- Each month, hours received from another legal person are invoiced at the executor’s cost tariff. Both sides invoice the gross amount and only the difference is paid (verrekening). VAT is due on the gross amounts, and municipalities and provinces may be able to reclaim it through the BTW-compensatiefonds (VAT compensation fund).
- The price is that exchange without money across layers of government is lost. We present this as an honestly named fallback, not as the main option.

**External capacity** is not settled in credits. Whoever bought it pays the provider’s price and charges it on at that price. The prototype logs external work, but its settlement line carries no amount yet.

> [!WARNING]
> **Known weak points**
>
> A convenant cannot move public-law powers, so emergency mode and the pause rule rest on voluntary agreement. The Aanwijzingen voor convenanten do not bind provinces and municipalities. The model has two price rules that must be explained clearly: the network rate for credits and the executor’s tariff for money. A participant that is always a net giver can keep a positive balance above the cap, because the year-end rule only pays out what debtors owe above the cap. A credit-track participant that works for money-track participants earns money, not credits, so when it later takes capacity from the credit track it goes into debt and, above the cap, pays in money. With four to six participants this is acceptable. Whether the exchange in kind is allowed under VAT and the Wet markt en overheid is open and is the first question for the lawyers.

---

## Governance

Governance has two levels: a network council for the rules and an operations team for daily decisions during a peak. A council that meets twice a year cannot decide who gets capacity on a busy afternoon. Each participant keeps control over its own data, models and offered capacity at both levels.

| Level | Who | How often | Decides |
| --- | --- | --- | --- |
| Network council | One seat per organisation: Minbzk, the Belastingdienst, the province and each pilot municipality (5 or 6 seats) | Twice a year, and on request | The convenant rules, the data class table, the shared cost formula, the quarterly token table (by written procedure, without a meeting), the plafond, the ondergrens, the 60% utilisation norm in the cost formula, the kritiek quota per participant, the share of a host’s capacity for kritiek work under the exception for a missing model, new participants. It reviews nodes with too many pauses or more than 30% deviation from the network rate. Each organisation has a veto on every rule about its own bijzonder data and its own kritiek reserve, for example the Belastingdienst for fiscal data. |
| Operations team | One operator per participant, with a rotating duty coordinator | Weekly, and on call during peaks | Changes to thresholds in the routing configuration, such as the minimum gain. Publishing the quarterly token table. Extending emergency mode once. The duty coordinator, a member of this team, declares it. |
| Each participant | Its own operator | Any time | Taking back its lent reserve for its own kritiek work under the pause rule. No network decision can take this away. |

### Voting in the council

Each organisation has one seat, so Minbzk and the Belastingdienst have a seat each although they are one legal person. The seats follow operational roles, not legal personality. Ordinary decisions need a simple majority. Changes to the settlement rules and to the convenant itself need two thirds of the seats. Each owner keeps its veto on rules about its own bijzonder data and its own kritiek reserve, and a majority cannot overrule it. The quarterly token table follows the written procedure: it takes effect unless a majority of the seats objects. Weak point: with three pilot municipalities, the municipalities hold half of the seats. The two-thirds rule and the vetoes limit that.

### Changing thresholds

A threshold change in the routing configuration is a versioned change that two operators from different organisations approve. Every change is logged with who, when and why. The data class table and the art. 67 rules cannot be changed this way, because only the council decides on them.

### Emergency mode

Described, not built. A participant hit by an event from a list agreed in advance asks the duty coordinator, a member of the operations team, who switches the network to emergency mode. The list covers events such as a cyber incident, an outage at a participant or a declared government crisis. An ordinary capacity shortage is never a reason, so emergency mode cannot be used to get around the limits on pausing. In emergency mode, guest batch work on other sites pauses. Besides the exception for a missing model, emergency mode is the only exception to the rule that kritiek work stays at home: kritiek work of the affected participant may run on other participants’ capacity. There it goes first among guest work, but after the host’s own kritiek work, so the host keeps its reserve right. Bijzonder data never leaves its owner, even in emergency mode. Emergency mode ends as soon as the event is over, and at the latest automatically after 72 hours. The operations team may extend it once, and any further extension needs the consent of the network council. The council reviews every use afterwards. The 72 hours are a proposal to test.

### Pause rule and emergency mode are different tools

|  | Pause rule | Emergency mode |
| --- | --- | --- |
| How often | Frequent | Rare |
| Scope | One node, only the owner’s own lent reserve | The whole network |
| Who starts it | Automatic, when the owner’s kritiek work arrives | The duty coordinator of the operations team, a person |
| Rules | Works within the normal allocation rules | May override the normal allocation rules for a time |
| Trigger | Own kritiek work | Only an event from the agreed list |
| End | When the owner’s kritiek work is done | After 72 hours, or after one extension by the operations team. A further extension needs the council |

### The log as a precondition

Every escalation step relies on the routing log, which shows why request X went to site Y. That only works if no party can change the log afterwards. The starter environment keeps the log in memory and does not sign it. We therefore treat a tamper-evident log as a precondition: each gateway signs its entries, entries are chained by hash, and both parties to a request keep a copy. The prototype writes one metadata-only log line per request. Signing and the hash chain are described, not built.

### Escalation path

1. The operators of the two sites resolve it with the routing log, within one working day, which is a proposal.
2. The duty coordinator of the operations team decides if they cannot agree.
3. The network council decides on appeal or when the conflict is about the rules.
4. The OBDO (Overheidsbreed Beleidsoverleg Digitale Overheid, the government-wide consultation on digital government) is the last step for conflicts between layers of government. It is an existing table where all layers meet, so the network does not need a new body.

---

## Alignment with the European Interoperability Framework

The model already covers the four layers of the European Interoperability Framework. This section only maps the existing parts to them.

| Layer | What covers it in our model |
| --- | --- |
| Legal | Convenant, standard service and processing agreements, joint-controller arrangement for the routing log, art. 67 AWR position |
| Organisational | Network council, operations team, escalation path, emergency mode |
| Semantic | Data classes, urgency classes, task types, the credit as unit, the token table, the format of a log line |
| Technical | OpenAI-compatible API, internal and external gateways, slot booking, signed hash-chained log, gateways that authenticate each other, for example with FSC (Federated Service Connectivity), which the Forum Standaardisatie put on its comply-or-explain list in 2026 |

---

## Prototype

The prototype runs these rules as code on simulated data. The [README](README.md#what-is-built-and-what-is-only-described) in this folder says what is built, how to run it, what is simulated and what is described here but not built. The rules themselves are configuration in `rules/`. Code is published under Apache-2.0, like the starter repository. The rules, the data and this document are published under CC BY 4.0, and material from the starter repository is credited to GovTechNL and contributors, with our changes marked.

### Run it

- **Core demo.** `python -m peakpool.demo` runs steps 0 to 6 of `docs/demo-script.md` with one command, on a fixed simulated clock, so two runs print the same output. The steps show work at home, a refusal without a data class, bijzonder work that stays home, an intern batch request that moves to another organisation, displacement, credits whose balances sum to zero with the Staat’s sub-accounts, and the occupancy table. The optional steps 7a to 11 of the script are not built.
- **Gateways over HTTP.** `python -m peakpool.gateway --all` starts one gateway per organisation. The README shows the requests to send and how to read the occupancy table and the log.
- **Measured impact.** `docs/impact.md` gives the commands for the starter simulator and the result below.

### Link to the starter's fictitious roles

The prototype uses the starter's fictitious roles, not real organisations. The participant `staat` is one fictitious legal person that covers the roles Ministerie (fictief) and Uitvoeringsorganisatie (fictief), so it shows the rule for work inside one legal person. It is not a model of Minbzk or the Belastingdienst, and no simulated number in the prototype describes a real organisation. One credit is one GPU-hour on the starter's reference GPU (speed factor 1.0), and the token table uses the H100 as that reference card.

### Measured impact

We ran the starter's own simulator in its peak scenario `piek-uitvoering`, with our displacement rule and our vertrouwelijk rule added. Commands, tables and the full explanation are in `docs/impact.md`. All figures are simulated. The share of own kritiek and interactief work at the site of the Uitvoeringsorganisatie (fictief) that stays within its norm is 35% with the starter's naive routing and 7% with its coordinated routing. With displacement it is 10%, and with our vertrouwelijk rule added it falls back to 7%. Displacement therefore gives a small gain, and our own rule for vertrouwelijk work takes it away again. The reason is that in the peak hours the work of that organisation that may not leave nearly fills its own node, so no routing rule can fix this peak.

For a peak of work that may not leave, the lever is capacity under the owner's own control, such as more own GPUs or a leased node under lawyer question 8, not routing. Routing and displacement help the organisations whose peak is shareable work. The same run shows a gap in our own configuration: vertrouwelijk work of the Gemeentelijke samenwerking (fictief) that needs a medium model finds no node with a processing agreement, so it waits. We name this as a limitation and do not change the configuration to hide it.

<a id="calibrating-the-year-end-cap"></a>

<details>
<summary><b>Calibrating the year-end cap</b> (click to open)</summary>


The year-end rule gets a configurable cap, the parameter `plafond`, which the prototype calibrates on simulated data instead of fixing by hand. The default is a cap of 5%, which carries a debt up to that size over to the next year. If the lawyers reject carry-over, the fallback is a cap of 0, which means full zeroing: all debt is settled in money under the year-end rule, so every balance returns to zero. Switching between the two is a change of one number.

The 5% is an anchor by analogy, not a derived value. Under the [Regeling agentschappen, art. 27(4)(c)](https://inview.nl/openCitation/id5016f872150d44629d447caf61876a6a/regeling-agentschappen-artikel-27), a baten-lastenagentschap may keep its own equity up to 5% of its average annual turnover over the last three years, and the excess is corrected. This applies to every such agentschap, for example SSC-ICT, which serves ministries for a fee. Our plafond uses the same kind of base: a participant’s annual turnover in the network, which is the hours it gave plus the hours it received.

#### Calibration step

1. Run the scenarios of the starter simulator over a simulated year. If the simulator cannot run a full year, build a synthetic year from the scenario demand profiles, clearly labelled as simulated.
2. Measure the typical year-end credit balance per organisation under normal operation, as a share of its annual turnover in the network.
3. Set the cap so that it covers normal fluctuation, but not a large chronic debt.

This calibration run is not part of the prototype. Until it is done, 5% and 10% are anchors, not calibrated values.

#### The negative balance limit in the same run

The same simulated year also calibrates `ondergrens`. The question is what maximum debt the fictitious roles reach in normal operation and in peaks. The limit should cover normal peaks, and a long peak that exceeds it shows where work moves to payment in money.

All data in this step is simulated, and the prototype and the pitch label it that way. The roles in the simulation are fictitious, and the result says nothing about the balances of any real organisation.

</details>

---

## Questions for the lawyers

Each question asks the lawyers to test a position we already took, so that their time goes to checking, not to designing.

1. **Hour-for-hour exchange.** The participants are separate legal persons (the Rijk, a province, municipalities) that exchange GPU-hours for GPU-hours during the year. Is that a taxable supply for VAT, given that the EU Court treats a non-monetary consideration as payment (C-230/87 Naturally Yours Cosmetics, C-33/93 Empire Stores)? Does it fit the cost-price rule of the Wet markt en overheid, or does it fall under the exception of art. 25h(2) Mededingingswet? If not, should each participant take an algemeen-belangbesluit under art. 25h(5) and (6) instead? Is it a public contract that needs the art. 2.24c Aanbestedingswet exemption? Note that a cap of 0 only settles the net balance at year end in money, so the gross exchange during the year stays an exchange in kind. Is that enough, or must each exchange be invoiced? If it is taxable, is our fallback correct: money settlement only between separate legal persons, with gross invoices on both sides and only the difference paid?
2. **Wgr.** The brief says Rijk participation in a gemeenschappelijke regeling needs a Royal Decree. A 2025 example shows a ministerial decision under art. 94 and 95 Wgr. Which is right for a network like ours?
3. **Signing.** Is it right that VNG cannot sign for municipalities and that each pilot municipality signs for itself? Can a convenant bind a ministry, a province and municipalities in one text?
4. **Procurement.** Does lending GPU-hours with a shared objective meet art. 2.24c Aanbestedingswet after Sambre & Biesme? Is a participant with its own nodes on the money track that mostly gives capacity a risk for the exemption? Can a participant without its own nodes, which only takes capacity and pays for it, join under the art. 2.24c exemption, or does it need a separate contract?
5. **External capacity.** What is the best way to buy commercial EU capacity for several participants at once: one lead buyer, an existing framework agreement, or a new joint tender? Can capacity of a public research facility be used under art. 2.24c, or does it need a procurement?
6. **Settlement.** Do budget rules allow settlement in credits, a carry-over of debt up to a 5% cap, and payment for debt above the cap to the creditors pro rata, each at its own cost tariff? Can the Rijk, with its cash and commitments budget system, book an exchange in kind at all, or is a monthly euro statement without payment not enough?
7. **Cost price formula.** Does our shared formula for the integrale kostprijs per normalised GPU-hour follow the Dutch calculation rules? In particular: which cost components may be included, whether a depreciation period of 4 to 5 years for GPUs is acceptable, how large the overhead share may be, whether a fixed utilisation norm of 60% is allowed as the basis, even though the tariff may then fall below the full cost price when real utilisation is lower, and what art. 25i Mededingingswet (Wet markt en overheid) requires of the calculation.
8. **Art. 67 AWR.** Does a leased node under the conditions above stay within the Belastingdienst’s own domain? Is an exemption by the Minister of Finance needed, or a statutory basis on the model of the Wgs?
9. **AVG.** Is the host a processor for the guest, and are the participants joint controllers for the routing log? Who answers a citizen after an incident? How long may the routing log be kept?
10. **AI Act.** Does running a high-risk task on another participant’s node change any provider or deployer duty? Which logs must a host hand over?
11. **BIO2.** Can participants rely on each other’s BIO2 statements, or does each shared node need its own audit?
12. **Liability.** Who is liable when a guest’s job causes an outage for the host’s own users?
13. **Emergency mode.** Can the operations team pause other participants’ work in emergency mode under a convenant, or does that need a stronger instrument?
14. **OBDO.** Is the OBDO the right last step for escalation?
15. **Framework law.** What should a framework law for sharing infrastructure between layers of government cover?

<a id="citation-check"></a>

<details>
<summary><b>Citation check</b> (click to open)</summary>


Three references from the first version were wrong and are corrected below, and several details could only be confirmed through secondary sources. The references of the first version were checked on 3 December 2026. The references added on 5 and 6 December 2026 are in the last rows of the table.

| Reference | Result | What we found |
| --- | --- | --- |
| Aanwijzingen voor convenanten, Stcrt. 2025, 34613 | Verified | Regulation of the Minister-President of 29 September 2025. It applies to the Rijk only. Decentral governments are advised to follow it. |
| Stcrt. 2025, 44020 and art. 94, 95 Wgr | Verified, with a nuance | A decision of the Minister of OCW of 10 December 2025 on Rijk participation in a gemeenschappelijke regeling, citing art. 94 and 95 Wgr. It is a ministerial decision, not a Royal Decree. The statute text of art. 94 was not read. |
| Art. 2.24c Aanbestedingswet, 20% limit | Verified | The conditions follow art. 12(4) of Directive 2014/24/EU, including the 20% open-market limit. |
| Sambre & Biesme | Corrected | The case numbers are joined cases C-383/21 and C-384/21. The test is objectives common to all participants. |
| Art. 25h Mededingingswet | Corrected | The exception between public bodies is art. 25h(2). Read through a third-party law reader and Dirkzwager, not on wetten.overheid.nl. |
| Eerste Kamer debate, September 2026 | Corrected | The linked document is a Tweede Kamer debate of 22 September 2026 on bill 35985. The Tweede Kamer passed the bill on 13 October 2026. The Eerste Kamer has not debated it yet. Re-checked on 5 December 2026: its committee issued a report on 17 November 2026, and the government’s reply is pending. |
| Art. 67 AWR, exemption by the Minister | Verified | Confirmed in Fiscale monografie 155 (2018). The exact text of paragraphs 1 and 2 could not be read, because the source sits behind a login. |
| Wgs | Verified | Stb. 2024, 198, in force since 1 March 2025. It covers four collaborations: the Zorg- en Veiligheidshuizen, the RIEC’s, the FEC and iCOV. Re-checked on 5 December 2026. |
| AI Act digital omnibus | Verified | In force since 27 July 2026. Annex III obligations apply from 2 December 2027. Recital 59 of the AI Act itself on tax authorities was read in full. The article numbers on provider and deployer duties were not re-read. |
| BIO2 version 1.3 and the Cyberbeveiligingswet | Verified | Confirmed through the government’s own site. The regulation under the Cyberbeveiligingswet was published in the Staatscourant on 7 August 2026 and makes BIO2 mandatory from 15 August 2026. Re-checked on 5 December 2026. |
| VNG governance page | Not re-checked | Used only for the role of the OBDO. |
| Regeling agentschappen, art. 27(4)(c) | Verified | A baten-lastenagentschap may keep its own equity up to 5% of its average annual turnover over the last three years, and the excess is corrected. This applies to every such agentschap. Checked on 5 December 2026. |
| C-230/87 Naturally Yours Cosmetics and C-33/93 Empire Stores | Verified through secondary sources | The case numbers and the rule that a non-monetary consideration counts as payment for VAT were confirmed through case summaries. The judgments themselves were not re-read. Checked on 5 December 2026. |
| Art. 25i Mededingingswet | Partly verified | An administrative body must charge at least the integrale kosten (full costs) for economic activities. Read in the version in force from 1 April 2013 to 1 July 2025. The current version could not be opened on the official site. An unofficial mirror shows the 2013 text as the current version, including part 3 on financing costs. Checked on 5 December 2026. |
| BTW-compensatiefonds | Verified | Municipalities and provinces are compensated for VAT on purchases for their non-business tasks, according to the explanatory memorandum to the Wet op het BTW-compensatiefonds (Kamerstukken 27293, nr. 3). Checked on 5 December 2026. |
| FSC on the comply-or-explain list | Verified through a government news page | Digital Government news of 1 June 2026, updated 23 June 2026, says that FSC (Federated Service Connectivity) was recently added to the comply-or-explain list of the Forum Standaardisatie. The list entry itself was not opened. Checked on 6 December 2026. |

</details>

<a id="sources"></a>

<details>
<summary><b>Sources</b> (click to open)</summary>


- [Aanwijzingen voor convenanten, Stcrt. 2025, 34613](https://zoek.officielebekendmakingen.nl/stcrt-2025-34613.pdf)
- [Ministerial decision on Rijk participation in a gemeenschappelijke regeling, Stcrt. 2025, 44020](https://zoek.officielebekendmakingen.nl/stcrt-2025-44020.pdf)
- [Directive 2014/24/EU, art. 12](https://www.legislation.gov.uk/eudr/2014/24/article/12/adopted)
- [VBK legal update on Sambre & Biesme, January 2023](https://www.vbk.nl/en/legalupdate/when-does-cooperation-between-contracting-authorities-qualify-exception-obligation)
- [Dirkzwager on the Wet markt en overheid bill, 4 November 2026](https://www.dirkzwager.nl/kennis/artikelen/strengere-regels-overheden-ondernemingsactiviteiten)
- [Eerste Kamer, bill 35985](https://www.eerstekamer.nl/wetsvoorstel/35985_aanpassing_bepalingen_over)
- [Rijksoverheid news on the Tweede Kamer vote, 13 October 2026](https://www.rijksoverheid.nl/actueel/nieuws/2026/10/13/tweede-kamer-voor-aanpassing-wet-die-eerlijke-concurrentie-mkb-en-overheid-regelt)
- [Tweede Kamer debate of 22 September 2026 on bill 35985](https://www.eerstekamer.nl/behandeling/20260922/voortzetting_behandeling_wijziging/document3/f=/vn2iij0w90xy.pdf)
- [Art. 67 AWR, exemption by the Minister of Finance, Fiscale monografie 155](https://www.inview.nl/document/id04cb9c08e1bd4266b438f63e6910a195)
- [Wgs entry into force, Rijksoverheid](https://www.rijksoverheid.nl/actueel/nieuws/2024/12/04/inwerkingtreding-wet-gegevensverwerking-door-samenwerkingsverbanden)
- [AI Act, Regulation (EU) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng/xhtml)
- [Digital omnibus on AI enters into force, Lewis Silkin](https://www.lewissilkin.com/insights/2026/07/27/the-digital-omnibus-on-ai-enters-into-force-today-102nedo)
- [BIO2 version 1.3 for all government tiers](https://www.nldigitalgovernment.nl/news/bio2-version-1-3-for-all-government-tiers/)
- [Governance of the digital government, VNG](https://vng.nl/artikelen/governance-digitale-overheid)
- [Regeling agentschappen, art. 27](https://inview.nl/openCitation/id5016f872150d44629d447caf61876a6a/regeling-agentschappen-artikel-27)
- [C-230/87 Naturally Yours Cosmetics, case summary](https://www.vatupdate.com/2021/05/29/flashback-on-ecj-cases-c-230-87-naturally-yours-cosmetics-the-taxable-amount-is-a-subjective-value-which-must-be-capable-of-being-expressed-in-monetary-terms/)
- [C-33/93 Empire Stores, case summary](https://swarb.co.uk/?p=97649)
- [Art. 25i Mededingingswet, version 2013 to 2025](https://inview.nl/document/id8646578ae08e4123a7c0b9d88322994a/mededingingswet-artikel-25i-integrale-kosten-01-04-2013-tot-01-07-2025)
- [Wet op het BTW-compensatiefonds, explanatory memorandum, Kamerstukken 27293, nr. 3](https://zoek.officielebekendmakingen.nl/kst-27293-3.pdf)
- [FSC 2.0 simplifies secure data exchange across government, Digital Government](https://www.nldigitalgovernment.nl/news/fsc-2-0-simplifies-secure-data-exchange-across-government/)
- [Starter repository of the challenge, govtechnl/onegov3-inferentie-netwerk](https://github.com/govtechnl/onegov3-inferentie-netwerk), commit c81608d of 25 November 2026
- The challenge brief and its legal annex (OneGov #3, Challenge 1)

</details>
