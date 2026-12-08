# SURF as an analogue for the inference network

Background research from 4 December 2026, done before the model was fixed. Where it suggests something, such as credits that expire or a central broker, [governance.md](../governance.md) decided otherwise and is leading. Labels: **[verified]** = from a public SURF or NWO source listed below; **[inference]** = our own conclusion, to be checked with lawyers or SURF.

## Main conclusion

SURF works as a model for the unit of account and for the legal form, but not for the mechanism of exchanging capacity. SURF is a central supplier from which members buy services. Members do not give their GPUs to each other and do not earn units for capacity they provide. That is the core of our task, so SURF offers no direct precedent for it.

Worth taking: a normalised unit (SBU) with weights per type of hardware, and a cooperative with the rule "at least 80% of activity for members" as the basis for inbesteding (in-house award without a tender). Not worth taking: allocation through a yearly expert review of applications, because inference is needed in real time.

## Legal form and governance

SURF is a cooperative, Coöperatie SURF U.A., owned by its members, with one operating company, SURF bv, 100% owned by the cooperative. **[verified]**

- Members: more than 100 education and research institutions. Condition: the main activity is education or research, and the institution is an aanbestedende dienst (contracting authority). **[verified]**
- Highest body: the Ledenraad (members' council) of 36 seats divided by sector. Decisions by absolute majority, no weighting by member size found. **[verified]**
- The Ledenraad approves the annual plan, the budget, the core service package and deals of 500,000 euro or more. **[verified]**
- A member must buy core services from SURF if it needs them; buying elsewhere needs a justification. **[verified]**
- "U.A." means members are not liable for the cooperative's debts. **[verified]**

For us: SURF keeps decisions on rules with the members and execution with one managed company. This is a template for separating "who writes the routing and settlement rules" from "who runs operations".

## Allocation and the SBU unit

Snellius capacity is accounted for in one normalised unit, the SBU (System Billing Unit), and allocated through NWO grants, institution contracts or direct contracts. **[verified]** An SBU is a weighted core-hour; SURF does not publish the reasoning behind the weights.

| Resource | SBU per hour | Price for an institution, euro per hour (17 euro per 1,000 SBU) |
| --- | --- | --- |
| 1 CPU core, thin node | 1 | 0.017 |
| Half an A100 (MIG) | 64 | 1.09 |
| 1 A100 GPU | 128 | 2.18 |
| 1 H100 GPU | 192 | 3.26 |

The price of 17 euro per 1,000 SBU is from SURF's 2027 rates, excluding VAT; the conversion to euro per GPU-hour is ours. **[inference]** An H100 weighs 1.5 times an A100, while for inference on large models the real difference is usually larger, so the weights are closer to hardware price than to useful work. **[inference]** Our conversion factor is therefore a policy decision of the council, not a technical truth.

## Payment, VAT and procurement

- No separate membership fee; members pay rates for packages and services, set yearly by the board in a tarievenbrief (rates letter). **[verified]**
- All rates are excluding VAT, so SURF charges VAT on computing services. **[inference]** Likely reason: the cost-sharing exemption (koepelvrijstelling, art. 11(1)(u) Wet OB) does not cover IT systems and is lost if non-members use the services. **[inference]**
- Members get services through inbesteding without a tender; at least 80% of SURF's activity is for members. **[verified]**
- The Wet markt en overheid is not mentioned in SURF's documents. **[verified that it is not mentioned]**

## Unused allocations and priority

Allocations are tied to a period (NWO grants 1 or 2 years, Research Cloud credits 12 months) and usage is charged by actual run time. **[verified]** Priority under scarcity is settled before work starts, at the review stage; in the queue the scheduler's fairshare applies. **[partly verified]** This is the weak point of the analogy: our scarcity arises in a specific hour and must be resolved automatically by rules written in advance.

## What carries over

| SURF element | Carries over? | Why |
| --- | --- | --- |
| Normalised unit with weights per GPU type | Yes | One number compares different GPUs; the network council approves the weights |
| U.A. cooperative with the 80% rule | Partly | Municipalities and provinces are separate legal persons and can join; Minbzk and Belastingdienst are one legal person, the Staat |
| Inbesteding without a tender | Partly | Only if members control the body and almost all work is for them; a market partner must be procured |
| Membership only for education and research | No | Our participants do not meet SURF's condition |
| Central supplier that owns the hardware | No | In our network capacity stays with each organisation |
| Allocation through a yearly review | No | Inference needs a decision in seconds |
| VAT on top of the rate | Partly | Inside the Rijk settlement goes through the budget; municipalities and provinces may reclaim VAT via the BTW-compensatiefonds; a tax lawyer must check |
| Fiscal data | Not applicable | SURF has no equivalent of the rule that fiscal data never leaves its owner; we solve it in routing |

## Credits in normalised GPU-hours

For: a normalised unit with hardware weights has worked for years **[verified]**, and NWO allocates computing time in SBU rather than money **[verified]**.

Against: at SURF nobody earns SBU by giving their own capacity, so credits earned for capacity provided have no precedent and should be presented that way **[inference]**. Settlement between different legal persons at SURF is always in money **[verified]**, which is why our model keeps a cost price in euro and settles debt above the plafond in money. Hardware weights decide who owes whom, so a participant with newer GPUs may dispute them **[inference]**.

## Sources

- [SURF: Members of SURF](https://www.surf.nl/en/about/members-of-surf)
- [SURF: Members' Council, BoD, SB, WTR](https://www.surf.nl/en/about/members-council-bod-sb-wtr)
- [SURF: Bestuurlijke inrichting](https://www.surf.nl/over-surf/bestuurlijke-inrichting)
- [Algemene lidmaatschapsvoorwaarden Coöperatie SURF U.A. (2020)](https://www.surf.nl/files/2020-12/algemene-lidmaatschapsvoorwaarden-m.i.v.-31-12-2020.pdf)
- [Reglement Ledenraad (2024)](https://www.surf.nl/files/2024-06/ledenraadsreglement-m.i.v.-12-06-2024.pdf)
- [Jaarstukken 2025 Coöperatie SURF U.A.](https://www.surf.nl/files/2026-06/jaarverslag_2025_cooperatie_surf_u.a.pdf)
- [SURF Diensten en tarieven 2027](https://www.surf.nl/files/2026-09/surf-diensten-en-tarieven-2027.pdf)
- [NWO/SURF Call for proposals: computing time 2026](https://www.surf.nl/files/2026-01/call-for-proposals-rekentijd-2026-en-def.pdf)
- [SURF: Small Compute applications (NWO)](https://www.surf.nl/en/small-compute-applications-nwo)
- [SURF: Snellius partitions and accounting](https://servicedesk.surf.nl/wiki/display/WIKI/Snellius+partitions+and+accounting)
- [VU: Snellius cost and access](https://rdm.vu.nl/tools/snellius/cost_access.html)
- [Taxence: koepelvrijstelling en niet-leden (CJEU C-77/19)](https://www.taxence.nl/btw-overdrachtsbelasting/geen-btw-koepelvrijstelling-als-niet-lid-kan-meeprofiteren/)
