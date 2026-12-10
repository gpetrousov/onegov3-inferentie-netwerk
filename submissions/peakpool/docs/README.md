# PeakPool docs

Start here if you review the PeakPool submission. All figures are simulated, and every organisation is a fictitious role from the starter repository. [governance.md](../governance.md) is the leading document. The other files explain it and add no rules of their own.

## Reading order

| # | File | What you get |
| --- | --- | --- |
| 1 | [../README.md](../README.md) | What PeakPool does, what is built and what is only described, how to run the tests, the demo and the gateways |
| 2 | [../governance.md](../governance.md), section "The model on one page" | The whole model on one page; the rest of the file gives the legal vehicle and its reasons, routing, allocation, settlement and governance |
| 3 | [process-logic.md](process-logic.md) | The main rules on one screen, then how one request is routed and settled (with flow diagrams), what the receiving node does, who decides, and which numbers are parameters |
| 4 | [demo-script.md](demo-script.md) | The demo steps with their expected results; the tests are written against them. Steps 0 to 6 are built (`python -m peakpool.demo`); the optional steps 7a to 11 are not |
| 5 | [lawyer-questions.md](lawyer-questions.md) | What is not decided yet, and which configuration switch changes if a lawyer says no |
| 6 | [token-table-method.md](token-table-method.md) | Where the credits per 1M tokens come from |
| 7 | [impact.md](impact.md) | The measured effect in the starter simulator (simulated) and the command that reproduces it |

The rules themselves are configuration in [../rules/](../rules/): change a value there and an outcome changes. Legal and policy sources with their check status are in governance.md (sections Citation check and Sources).

Licence: CC BY 4.0. Material from the starter repository is credited to GovTechNL and contributors, with our changes marked.
