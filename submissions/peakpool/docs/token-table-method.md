# Token-to-credit table: method and grounding

How the credits per 1M tokens were derived. The leading text of the table and its rules is [governance.md](../governance.md) (section Settlement). All values are simulated proposals.

## Main conclusion

Our earlier draft table, like the starter repository, priced an output token at 10 times an input token. That ratio is wrong. Published H100 measurements show that an output token costs about 2 to 3 times as much as an input token, not 10 times. So the earlier draft overstated output tokens by about 2.5 times, and understated input tokens for the medium and large models by about 1.5 to 2 times. It overstated the embedding model by about 5 times.

The "10 times" ratio appears in commercial API prices, but that is a pricing decision, not the physics of the card. A jury with technical experience may challenge a pitch that says output costs 10 times more because tokens are generated one at a time.

## Table

Values in credits per 1M tokens. One credit is one GPU-hour on the starter's reference GPU (speed factor 1.0), and the table uses the H100 as that reference card. "Measured" means the card at full load in the benchmark. "Proposed" means the measurement multiplied by 3 to reflect real node operation.

| Model class | Basis (model, source) | Input measured | Output measured | Input proposed | Output proposed | Earlier draft (input / output) | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| klein, ~8B | Llama 3.1 8B, FP8, 1×H100, [TensorRT-LLM](https://nvidia.github.io/TensorRT-LLM/0.20.0rc1/performance/perf-overview.html) | 0.004 | 0.013 | 0.012 | 0.04 | 0.01 / 0.10 | Measurement published, conversion ours |
| middel, ~24B | Interpolated between 8B and 70B by parameter count; cross-checked with Mistral Small 3.1 24B on another card, [Fujitsu](https://sp.ts.fujitsu.com/dmsp/Publications/public/wp-llm-inference-benchmark-en.pdf) | 0.013 | 0.035 | 0.04 | 0.10 | 0.025 / 0.25 | Derived, no direct H100 measurement |
| groot, ~70B | Llama 3.1 70B, FP8, 2×H100, [TensorRT-LLM](https://nvidia.github.io/TensorRT-LLM/0.20.0rc1/performance/perf-overview.html) | 0.039 | 0.088 | 0.12 | 0.26 | 0.06 / 0.60 | Measurement published, conversion ours |
| embedding | bge-m3 (0.6B), TEI, 1×H100, [Runpod](https://www.runpod.io/blog/gpu-embedding-workloads-benchmark) | 0.0004 | none | 0.001 | none | 0.005 / none | Measurement published, conversion ours |

Example: 20M input and 2M output tokens on a large model give 20 × 0.12 + 2 × 0.26 = 2.92 credits.

For converting A100 hours to credits, the SURF factor of 0.67 stays, with the caveat under weak points.

## How it was calculated

NVIDIA publishes throughput for several combinations of input and output length. Two extreme cases separate the cost of an input token from the cost of an output token: "2048 input, 128 output" is almost entirely reading, and "128 input, 2048 output" is almost entirely generation.

1. For each case, GPU time per request = number of cards / (throughput / output length). We assume the published figure means output tokens per second. A check against the card's compute power confirms this: otherwise reading the input would be 10 times slower than physically possible.
2. Solve request time = a × input tokens + b × output tokens. For Llama 8B: a ≈ 15 µs and b ≈ 46 µs per token. For Llama 70B on two cards: a ≈ 142 µs and b ≈ 315 µs per token, counted per card.
3. Check on a third case, "1000 input, 1000 output": the model predicts 0.061 and 0.457 GPU-seconds per request, the published data give 0.066 and 0.456. The difference is below 10%.
4. Multiply by 1M tokens and divide by 3,600 seconds to get H100-hours per 1M tokens.
5. Embeddings: 1,240 texts of 512 tokens per second, about 635,000 tokens per second on one H100.

**Why a multiplier of 3.** The benchmark loads the card to its limit: all requests queue at once, they have the same length, and precision is FP8. In a real network requests arrive unevenly, interactive tasks have a latency limit, and many nodes run in BF16, about 1.5 to 2 times slower than FP8. The multiplier of 3 is our estimate, not a measurement; a reasonable range is 2 to 5. It is set once for all models. The quarterly review moves it toward the network's own measured figures, by at most 20% per quarter.

Idle GPU time is not part of the credits. The cost tariff covers it through the 60% utilisation norm, so the multiplier must not compensate for idle time a second time.

## Check against market prices

In euros, the table comes out below commercial API prices. For the conversion we use SURF's H100 hourly price of about 3.26 euro excluding VAT. That is somewhat above the European rental range of 2.50 to 3.20 US dollars per hour, about 2.20 to 2.80 euro ([Lyceum](https://lyceum.technology/magazine/renting-an-h100-by-the-hour-in-europe-what-it-actually-costs/), as of 1 October 2026).

| Model | Our table, euro per 1M (input / output) | Earlier draft, euro (input / output) | [Scaleway](https://scaleway.com/en/pricing/model-as-a-service), euro per 1M (input / output) |
| --- | --- | --- | --- |
| ~8B (Llama 3.1 8B) | 0.04 / 0.13 | 0.03 / 0.33 | 0.20 / 0.20 |
| ~70B (Llama 3.3 70B) | 0.39 / 0.85 | 0.20 / 1.96 | 0.90 / 0.90 |

A commercial price includes margin, idle time and reserve, so a cost price should be below it. Our table meets this. The earlier draft's output price on the large model, 1.96 euro, was twice the commercial price.

## Uncertainty and weak points

The biggest uncertainty is the multiplier of 3, not the benchmarks. If it is really 2 or 5, all figures move a third down or two thirds up, but the ratios between models and between input and output stay the same.

- **The medium model is not measured directly.** It is derived from 8B and 70B. The cross-check against Mistral Small 24B on an RTX PRO 6000 matches if that card is about half as fast as an H100, which is also an assumption.
- **Meaning of the NVIDIA figure.** The page does not say directly that only output tokens are counted. We checked this against the physical limit of the card, but it is an inference.
- **Long documents cost more.** With 5,000 input tokens, the real cost on the 8B model is about 45% above the simple formula. We name it and leave it to the quarterly review.
- **The A100 factor.** SURF's 0.67 describes general compute. The A100 has no FP8, so for inference it is more likely half as strong as an H100. This does not affect credits for tokens, but it does affect the limit based on opened capacity and the cost tariff.
- **Answer to "where do the numbers come from":** "The starting factors come from NVIDIA's published H100 measurements, with a margin for real load. Every quarter, the network's own data from the log moves them toward measured values, by at most 20% per quarter."

## Sources

- [TensorRT-LLM, performance overview](https://nvidia.github.io/TensorRT-LLM/0.20.0rc1/performance/perf-overview.html): Llama 3.1 8B and 70B on H100, FP8, maximum load.
- [Fujitsu, LLM inference benchmark](https://sp.ts.fujitsu.com/dmsp/Publications/public/wp-llm-inference-benchmark-en.pdf): Mistral Small 24B on RTX PRO 6000, vLLM.
- [Runpod, GPU embedding workloads benchmark](https://www.runpod.io/blog/gpu-embedding-workloads-benchmark): bge-m3 on H100, TEI.
- [NVIDIA, MLPerf Inference v4.1](https://developer.nvidia.com/blog/nvidia-blackwell-platform-sets-new-llm-inference-records-in-mlperf-inference-v4-1): Llama 2 70B on H200, about 4,400 tokens per second per card, same order of magnitude.
- [Scaleway, Generative APIs pricing](https://scaleway.com/en/pricing/model-as-a-service): prices per 1M tokens.
- [Lyceum, renting an H100 in Europe](https://lyceum.technology/magazine/renting-an-h100-by-the-hour-in-europe-what-it-actually-costs/): 2.50 to 3.20 US dollars per hour.
