# Lawyer questions that can change the code

Seven of the 15 questions in [governance.md](../governance.md#questions-for-the-lawyers) (section Questions for the lawyers) can change what the code does. For each, we build the default now and keep the alternative as one configuration switch, so a lawyer's answer never blocks the build. The switches are in [rules/parameters.yaml](../rules/parameters.yaml), under `switches`. Numbers are the question numbers in governance.md. Every legal position is a hypothesis, not legal advice.

| Q | Question, short | What the answer can change | We build now | Switch if the answer goes against the default |
| --- | --- | --- | --- | --- |
| 1 | Is the hour-for-hour exchange between separate legal persons a taxable supply for VAT, or against the Wet markt en overheid (market and government act)? Is the art. 25h(2) exception enough? | The whole settlement: credits between legal persons may have to become monthly money invoices | Credits between credit-track participants | `settlement_mode: fallback`: money between separate legal persons, gross invoices, net payment; credits only inside one legal person (`staat` in the prototype); tracks, plafond and ondergrens switched off |
| 6 | Do budget rules allow credits, carry-over of debt up to 5%, and pro rata payment above the cap? Can the Rijk book an exchange in kind at all? | Year-end rule and how often money is settled | plafond = 5%, debt above the cap paid yearly | `plafond.share_of_annual_turnover: 0` (full zeroing); `settlement_frequency: quarterly` instead of yearly. The prototype settles one simulated day, so no code reads this switch yet |
| 7 | Does our cost formula follow Dutch calculation rules (components, 4 to 5 year depreciation, overhead share, fixed 60% norm)? | The tariff script and its inputs | Formula with all components and a 60% norm | Change `tariff.components` or `tariff.utilisation_norm`; or `use_actual_utilisation: true` instead of the norm |
| 8 | Does a leased node under the 5 conditions stay within the Belastingdienst's own domain under art. 67 AWR? | Whether bijzonder can ever be routed to a node at another site | Bijzonder only on the owner's own sites. Its intern and openbaar work moves out first, but routing cannot solve a peak of bijzonder work (see [impact.md](impact.md)) | If yes: `leased_nodes_allowed: true` and a node flag `leased_to: <owner>` in nodes.yaml, eligible only for that owner's bijzonder work |
| 9 | Is the host a processor for the guest, are participants joint controllers for the routing log, and how long may it be kept? | Log fields and retention | Metadata-only log, kept at least until the year-end reconciliation | `log.retention` as one config value, which no code reads yet. Drop names from `log.fields` if asked; `LogRecord` in `peakpool/contract.py` must then drop the same field, or writing the log fails closed |
| 10 | Does running a high-risk task on another participant's node change any provider or deployer duty under the AI Act? Which logs must a host hand over? | Which nodes are eligible for high-risk requests, and which log fields a host keeps | Described, not built: a high-risk label on the request; the router sends it only to nodes that keep the logs the deployer needs | `high_risk_log_filter_enabled: true`, with the node flag `keeps_deployer_logs` in nodes.yaml, and the list of log fields a host keeps |
| 13 | Can the operations team pause others' work in emergency mode under a convenant? | Whether emergency mode exists in the logic | Described only, not built | `emergency_mode_enabled` stays false; kritiek then leaves home only under the missing-model exception |

## Questions that do not change the build

These stay in governance.md for the lawyers and the pitch, but no answer changes the code or the flow:

- Q2 Wgr: Royal Decree or ministerial decision for the Rijk to join a gemeenschappelijke regeling (joint arrangement).
- Q3 Signing: is it right that VNG cannot sign for municipalities, and can one convenant bind all layers?
- Q4 Procurement: can a participant without own nodes join under art. 2.24c Aanbestedingswet, and is a money-track node owner that mostly gives a risk? If not, a participant without nodes needs a separate contract; start mode stays the same in code.
- Q5 External capacity: lead buyer, framework or joint tender; research facilities. Routing is the same whichever way it is bought.
- Q11 BIO2: can participants rely on each other's BIO2 statements, or does each shared node need its own audit?
- Q12 Liability for outages caused by guest work.
- Q14 OBDO as the last escalation step.
- Q15 Content of a future framework law.
