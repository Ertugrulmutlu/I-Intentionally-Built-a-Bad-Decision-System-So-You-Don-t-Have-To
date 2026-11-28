# Intentionally Bad vs Good Decision System

**An educational experiment in software reliability, hidden state, and deterministic decision pipelines.**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Dependencies](https://img.shields.io/badge/Dependencies-Standard%20Library-596579)
![Type](https://img.shields.io/badge/Project-Educational%20Experiment-596579)

[Read the original article on DEV Community](https://dev.to/ertugrulmutlu/i-intentionally-built-a-bad-decision-system-so-you-dont-have-to-417j)

## Why this project exists

A decision system can produce valid-looking outputs while becoming increasingly unreliable. Hidden state, randomness, implicit dependencies, and uncontrolled side effects can make it difficult to reproduce or explain a decision.

This repository contrasts two small rule-based implementations of the same high-level task: turning input text into a stock-related action recommendation. No trained model, LLM, external API, or dataset is required. The goal is to isolate software engineering failure modes in a simple, inspectable example.

## How it works

```mermaid
flowchart TD
    T[Input text] --> B[Bad pipeline]
    T --> G[Good pipeline]
    B --> BK[Keyword extraction and raw input logging]
    BK --> BS[Scoring with global state and random jitter]
    BS --> BA[Action recommendation and file output]
    G --> GK[Deterministic tokenization and keyword extraction]
    GK --> GS[Scoring with explicit configuration]
    GS --> GA[Typed result with action and metadata]
```

| Design dimension | Intentionally bad | Improved |
| --- | --- | --- |
| State | Shared mutable module globals | Explicit input and configuration |
| Scoring | Accumulated score and random jitter | Score computed from the current input |
| File I/O | Hidden logging and action writes | No dataset or output file writes in the pipeline |
| Configuration | Inline constants | Frozen configuration dataclass |
| Output | Dictionary with diagnostic note | Typed result dataclass |
| Observability | Printing mixed into the pipeline | Structured result returned to the caller |
| Timing | Hard-coded artificial delay | Configurable artificial delay |

The two implementations use different tokenization and scoring details; this is a teaching comparison, not a controlled ablation that isolates a single causal factor. The improved version is deterministic for fixed input and configuration, but its decisions are still illustrative heuristics, not validated business recommendations.

## Quick start

Python 3.10+ recommended. The standard library is sufficient; there are no third-party runtime dependencies.

```bash
git clone https://github.com/Ertugrulmutlu/I-Intentionally-Built-a-Bad-Decision-System-So-You-Don-t-Have-To.git
cd I-Intentionally-Built-a-Bad-Decision-System-So-You-Don-t-Have-To
python -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux/macOS, use `source .venv/bin/activate` instead.

Run the side-by-side comparison:

```bash
python compare.py
```

The default comparison repeats the same input five times per implementation within one process. It reports elapsed time, unique scores, score values, unique actions, and action counts. Expect the bad system's score to drift and the good system's score and action to remain stable. Exact bad-system values vary due to randomness; action changes are possible, not guaranteed.

The bad system writes raw input and recommendations to `tmp/log.txt` and `tmp/action.txt` relative to the working directory. Use synthetic input only. Its state resets when a fresh Python process starts, although the log file persists.

### Run either implementation independently

```bash
python bad_system.py
python good_system.py
```

### Use the improved pipeline from Python

```python
from good_system import PipelineConfig, run_pipeline

config = PipelineConfig(simulate_latency_sec=0)
result = run_pipeline("A new sneaker trend is emerging.", config)

print(result.keywords)
print(result.score)
print(result.action)
```

The output is a `PipelineResult` with keywords, score, action, and metadata. The configuration above disables the artificial delay.

## Tests

```bash
python -m unittest discover -s tests -v
```

The regression suite checks that the improved pipeline is repeatable, independent of previous requests, and handles empty input; it also demonstrates the deliberately bad system's score accumulation and file side effects in an isolated temporary directory. Random jitter is mocked in the bad-system test so the failure demonstration is repeatable.

## Repository structure

```text
.
├── bad_system.py       # Deliberately stateful, side-effect-heavy pipeline
├── global_state.py     # Shared mutable state used by the bad pipeline
├── good_system.py      # Deterministic, explicitly configured pipeline
├── compare.py          # Repeated-input comparison and reporting
├── tests/
│   └── test_systems.py # Standard-library regression tests
├── .gitignore
└── README.md
```

## Limitations

- This is a rule-based toy system, not an actual AI model or stock decision service.
- Stability does not establish accuracy, fairness, or correctness of recommendations.
- The timing comparison includes artificial delays and console/file I/O. It is not a meaningful throughput benchmark.
- The improved implementation is an example of better design, not a production-ready architecture.
- The bad implementation intentionally logs raw input; never use sensitive or real customer data in this demonstration.

## Author and further reading

Built by Ertuğrul Mutlu.

- [Original article and failure taxonomy](https://dev.to/ertugrulmutlu/i-intentionally-built-a-bad-decision-system-so-you-dont-have-to-417j)
- [Personal website](https://ertugrulmutlu.github.io)

The repository currently has no explicit license file. Do not assume an open-source license has been granted.
