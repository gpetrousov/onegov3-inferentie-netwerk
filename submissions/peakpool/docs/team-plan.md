# Team plan, 7 to 10 December 2026

The core demo runs end to end by Wednesday 18:00, the demo freezes on Thursday at 11:00, and we submit on Alkemio before 13:00 (hard deadline 14:00). The board has 12 cards; each owner breaks their own cards into steps. Names behind the roles are on the GitHub board.

## Roles

- **Runtime owner**: everything that runs (nodes, gateways, routing, log writer, occupancy view, demo runner). Chooses own tools and plans own steps.
- **Rules owner**: rules as config and as code (rule checks and settlement), expected demo results, docs, slides, pitch, submission. Edits only `rules/`, `peakpool/settlement/`, `peakpool/plugins/` and `docs/` in `submissions/peakpool/`.

## The core demo

These must run by Wednesday 18:00. Everything else is extra.

1. A request without a data class is refused with a reason (fail closed).
2. A bijzonder request stays home and waits in the home queue.
3. Home is full, so an intern batch job of `uitvoering` goes to `provincie`, and the log says why and which nodes were rejected.
4. The freed home slot runs the waiting bijzonder request (displacement).
5. The token count becomes credits, and the balances of all participants sum to zero.
6. One occupancy table shows every node, and every output says simulated.

## Board

| Card | Owner | Done when | By |
| --- | --- | --- | --- |
| 1. Interface contract draft | Both | The runtime owner has read the draft in [interface-contract.md](interface-contract.md) and changed what is needed, in the draft or in code | Mon 7 Dec |
| 2. Fork, board and dev setup | Runtime owner; rules owner sets up own machine | Public fork with Issues on, both can push, starter tests green, our folder skeleton in CI | Tue 8 Dec |
| 3. Demo expected results | Rules owner | `docs/demo-script.md` gives input, decision, reason and credits per demo step | Mon 7 Dec |
| 4. Rules as config and rule checks | Rules owner | Config files in `rules/` and rule checks in `peakpool/plugins/` pass their tests | Tue 8 Dec |
| 5. Settlement | Rules owner | `credits_for`, the tariff script and `settle()` pass their tests on a sample log | Wed 9 Dec, 13:00 |
| 6. Core routing demo | Runtime owner | The six core steps above run with one command, twice in a row | Wed 9 Dec, 18:00 |
| 7. Settlement in the demo | Both | Balances print after the demo run and sum to zero | Wed 9 Dec, 18:00 |
| 8. Extras after the core | Runtime owner | As many as fit, in this order: model for the task, receiver admission check, pause rule, one real Ollama call | Thu 10 Dec, 09:30 |
| 9. Impact number | Rules owner | Starter simulator baseline for `uitvoering` recorded in `docs/impact.md` | Tue 8 Dec |
| 10. README and docs | Rules owner; runtime owner adds run commands | A stranger runs the demo from the README; it claims nothing that is not built | Wed 9 Dec, evening |
| 11. Slides and pitch | Rules owner | At most 10 slides, pitch timed at 3 minutes or less | Thu 10 Dec, 12:00 |
| 12. Freeze and submit | Both | Tag `demo-freeze` at 11:00, backup video, Alkemio submission confirmed | Thu 10 Dec, 13:00 |

Not on the board, only if time is left: web page, GreenPT step, booking into a reserve window, monthly euro statement, missing-model exception in the router, signed hash-chained log, year-end run. Whatever is not built is listed in the README as described, not built.

## Checkpoints

1. Monday evening: contract draft shared, fork exists, cards on the board.
2. Tuesday evening: rule checks and settlement pass their tests on a sample log; three nodes start with one command.
3. Wednesday 13:00: one request goes from `uitvoering` to `provincie` and writes a log line.
4. Wednesday 18:00: the core demo runs end to end. If not, card 8 shrinks to the model for the task only.
5. Thursday 11:00: demo freeze. After this only README and slide text change.

## Open questions

- Who owns the fork? Default: the runtime owner, with the rules owner as collaborator.
