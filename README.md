# Promptbench

A small evaluation runner for text models. It keeps every case, including
provider failures, in the aggregate score and compares reports against the
same dataset fingerprint. Python 3.10+; no runtime dependencies.

## Try it without a model

```sh
python3 -m promptbench examples/basic.jsonl --answers examples/answers.json --output baseline.json
python3 -m promptbench examples/basic.jsonl --answers examples/answers.json --output candidate.json
python3 -m promptbench.compare baseline.json candidate.json
```

Recorded answers are supplied explicitly. They are not model inference.
Each JSONL case needs a unique `id`, `prompt`, `expected` and optional `metric`:
`exact` compares normalized text, `contains` checks a normalized substring,
and `tokens` calculates bag-of-words F1. These lexical metrics are useful for
small regression sets; they do not measure general answer quality or factuality.

## Use an existing model

```sh
python3 -m promptbench examples/basic.jsonl --provider ollama --model YOUR_INSTALLED_MODEL
```

The local endpoint defaults to `http://127.0.0.1:11434`. `--base-url` overrides
it. The runner never downloads a model. Hosted providers `openai` and `anthropic`
require an explicit model name and `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`.
Hosted requests can incur charges; they are not part of the default example.
All calls are sequential. Errors are reported by class without copying secrets
or provider response bodies into the report. Reports include model answers,
so review them before sharing sensitive datasets.

Exit status is 0 for a completed run, 1 for any failed cases, and 2 for invalid
input. Comparison returns 1 for score regressions or a larger error count.
Latency is measured per request and includes local overhead; it is not a
throughput benchmark. The tiny included dataset demonstrates the file format,
not a meaningful model ranking.

```sh
python3 -m unittest discover -s tests -v
python3 -m pip install -r requirements-dev.txt
ruff check .
```
