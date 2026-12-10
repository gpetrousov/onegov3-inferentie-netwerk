# Tariff inputs: where the numbers come from

SIMULATED. The sites are fictitious (starter `data/network.yaml`), so these are not costs of any real organisation. They are public market prices applied to the fictitious GPU counts, so that the cost formula has plausible inputs and nobody sets a price by hand. A real participant enters its own figures from its own accounts once a year (governance.md, Cost tariff).

None of these numbers is in governance.md: it gives only the formula, its components and the 60% norm. Every figure below is a simulated proposal to test.

Formula (`peakpool/settlement/tariff.py`): tariff = sum of the seven yearly components / (utilisation norm 0.60 × available normalised GPU-hours per year). Available hours = sum over the participant's sites of `gpus × speed_factor × 8760`.

Normalised = the starter's speed_factor, standing in for governance's card-type weights. Simplification (review #60): governance.md (Settlement, unit) normalises by card type (H100 = 1.0, A100 = 0.67); the starter has no card types, so the prototype uses `speed_factor`, as the router does for run times.

## Public figures used

Not verified (review #60): the figures and links below come from the PR author and were not verified by the team.

| Figure | Value | Source |
| --- | --- | --- |
| 8-GPU H100 server (HGX/DGX class) | about USD 285,000 (range 250,000 to 320,000) | [IntuitionLabs, data center GPU prices](https://intuitionlabs.ai/articles/data-center-gpu-prices) |
| Server power | 10.2 kW max per 8-GPU system, so 1.275 kW per GPU | [NVIDIA DGX H100 user guide](https://docs.nvidia.com/dgx/dgxh100-user-guide/introduction-to-dgxh100.html) |
| Energy per GPU-hour | 0.9 to 1.0 kWh per site | starter `data/network.yaml`, `kwh_per_gpu_hour` (fictitious) |
| Electricity price | EUR 0.245 per kWh incl. VAT and tax, non-household 500 to 2,000 MWh, 2026 first half; EUR 0.2025 without 21% VAT | [CBS 85666ENG](https://www.cbs.nl/en-gb/figures/detail/85666ENG) |
| Data centre capacity | EUR 145 per kW per month, FLAPD markets incl. Amsterdam, 20 MW+ deals, 2026 | [CBRE press release, 14 May 2026](https://www.cbre.com/press-releases/data-centre-capacity-pricing-in-europe-set-for-double-digit-growth-amid-supply-constraints) |
| Staff cost | EUR 101,000 salary cost per FTE per year, scale 11 CAO Rijk 2026 | [Handleiding overheidstarieven 2026](https://regieorgaan-sia.nl/sites/sia/files/media-files/handleiding_overheidstarieven_2026.pdf), table 2 |
| Overhead | EUR 28,000 per FTE per year | same, paragraph 2.4 |
| Software licence | USD 4,500 per GPU per year (NVIDIA AI Enterprise list price) | [NVIDIA AI Enterprise pricing](https://docs.nvidia.com/ai-enterprise/planning-resource/licensing-guide/latest/pricing.html) |
| Interest | 2.526% (new 5-year Dutch State Loan, January 2026) | [DSTA, 13 January 2026](https://english.dsta.nl/latest/news/2026/01/13/new-5-year-dsl-3031-raises-€-x.xx-billion) |
| Exchange rate | 1 EUR = 1.1383 USD (ECB reference rate, 1 July 2026) | [ECB](https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2026/07/20260701.pdf) |

## Own assumptions (labelled, change them here if the team disagrees)

| Assumption | Value | Why |
| --- | --- | --- |
| Depreciation period | 5 years | governance.md allows 4 to 5 years |
| Same server price per GPU at every site | yes | the starter's `speed_factor` 1.25 at uvo-rc1 has no price; a faster card would cost more |
| Energy used | `kwh_per_gpu_hour` × 8760 × 0.60 | the same 60% the utilisation norm assumes; idle use is left out |
| PUE (cooling and building overhead on power) | 1.3 | rough figure for an older enterprise data centre |
| Data centre capacity contracted | 1.275 kW per GPU | server maximum, as a colocation contract would be sized |
| Staff | 1 FTE per 16 GPUs, at least 0.25 FTE per site | no public norm found; this is the biggest guess |
| Financing | half the purchase price outstanding on average × interest | straight-line depreciation |
| VAT | left out everywhere | comparable across participants; how VAT works between them is lawyer question 1 |

## Result per participant (EUR per year, rounded)

| Component | staat (18 GPUs, 2 sites) | provincie (4 GPUs) | gemeenten (2 GPUs) |
| --- | ---: | ---: | ---: |
| depreciation | 112,668 | 25,037 | 12,519 |
| electricity_and_cooling | 24,073 | 4,981 | 2,490 |
| datacenter_space | 39,933 | 8,874 | 4,437 |
| staff | 113,625 | 25,250 | 25,250 |
| licences | 71,159 | 15,813 | 7,907 |
| overhead | 31,500 | 7,000 | 7,000 |
| financing | 7,115 | 1,581 | 791 |
| available normalised GPU-hours | 183,960 | 35,040 | 17,520 |
| **tariff (EUR per normalised GPU-hour)** | **3.62** | **4.21** | **5.75** |

Without the licence line the tariffs are 2.98, 3.46 and 4.99. Small sites cost more per hour because staff does not shrink with the GPU count. gemeenten opens no GPUs to the network (`gem-shared` floor(2 × 0.30) = 0), so its tariff is computed but never charged to anyone in the demo.
