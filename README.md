# CodeRuleGuard

**Mining Project-Specific Coding Rules for Automated Code Review**

AI3602 Data Mining Open Project · Group 23  
Yixuan Jiang · Zhouming Zhang · Jaegoo Kang

![CodeRuleGuard poster](poster/poster_A1_academic_en.png)

CodeRuleGuard mines scope-aware coding conventions from pinned Python
repositories and turns them into evidence-grounded code review rules. It also
discovers reverse bad patterns, reviews individual files or diffs, proposes
repairs with a deterministic AST repairer or Qwen3-8B, and accepts a patch only
after deterministic local validation.

## Highlights

- 6 pinned repositories: Requests, Flask, HTTPX, FastAPI, Pydantic, and Pytest
- 1,552 Python files and 31,090 module, class, and function transactions
- 7,975 initial candidates, 1,279 quality-qualified candidates, and 61 final rules
- 31 reverse-mined bad patterns with snapshot or commit-history evidence
- Held-out mutation evaluation: 0.955823 precision, 1.000000 recall, and 0.977413 F1
- Original held-out source alert rate: 4.9569% over 1,856 applicable pairs
- 8/8 applicable historical pairs alert before the real change and clear afterward
- Qwen3-8B and deterministic AST repair paths both validate 7/7 fixed cases
- 41 regression tests covering mining, review, repair, and validation

The complete metrics are stored in [`results/summary.json`](results/summary.json).

## System Pipeline

1. Convert modules, classes, and functions into AST-feature transactions.
2. Split files deterministically into training, validation, and held-out test sets.
3. Mine rules conditioned on repository, exact scope, entity kind, name tokens,
   and existing features.
4. Apply validation confidence, Wilson lower-bound, stability, project-specificity,
   reciprocal-merge, and dominance-pruning gates.
5. Reverse-mine repeated missing expectations and historically removed structures.
6. Review new source files or diffs and attach rule IDs and source evidence.
7. Generate a local repair candidate with deterministic AST editing or Qwen3-8B.
8. Validate syntax, context preservation, target resolution, new findings, and
   change size before exposing a patch as validated.

See [`docs/methodology.md`](docs/methodology.md) and
[`docs/experiment_report.md`](docs/experiment_report.md) for details.

## Quick Start

Requirements:

- Python 3.12 or newer
- Git
- No third-party Python package is required for the core pipeline or local demo

Run the regression tests:

```bash
python -m unittest discover -s tests -v
```

Start the offline demo with deterministic AST repair:

```bash
python scripts/serve_demo.py --repair-provider deterministic
```

Open <http://127.0.0.1:8765> in a browser.

![CodeRuleGuard demo](demo/demo_home.png)

The page can load saved held-out violations, run evidence-grounded review, show
repair diffs, validate a candidate, and apply a validated patch to the editor.
See [`docs/demo_guide.md`](docs/demo_guide.md) for the recommended walkthrough.

## Optional Qwen Repair

The Qwen client uses an OpenAI-compatible `/v1/chat/completions` endpoint. Keep
credentials in environment variables and never commit them:

```bash
export QWEN_API_KEY='your-api-key'
export QWEN_BASE_URL='https://your-service.example/v1'
export QWEN_MODEL='qwen3-8b-sat'
export QWEN_CONTEXT_TOKENS='8192'
export QWEN_MAX_OUTPUT_TOKENS='1800'
export QWEN_MAX_CONTEXT_CHARS='7200'

python scripts/serve_demo.py --repair-provider both
```

The browser receives no API key. Both candidate providers use the same local
validator, and the demo can compare their patches side by side.

## Review a File or Diff

`--path` must be the repository-relative path because exact parent directories
are part of the mined rule scope.

```bash
python scripts/review_code.py \
  --repository flask \
  --path src/flask/app.py \
  --file /path/to/app.py
```

Provide `--before` to report only findings introduced by a change:

```bash
python scripts/review_code.py \
  --repository flask \
  --path src/flask/app.py \
  --before /path/to/app_before.py \
  --file /path/to/app_after.py
```

## Reproduce the Mining Results

Download the pinned source snapshots and history repositories:

```bash
python scripts/fetch_data.py \
  --source-root data/snapshots \
  --history-root data/history
```

Run the complete deterministic pipeline:

```bash
python scripts/run_pipeline.py \
  --source-root data/snapshots \
  --history-root data/history \
  --output results_reproduced
```

The published `results/` directory contains the final rules, bad patterns,
evaluation outputs, ablation data, and fixed repair evaluations used in the
poster and project report.

## Repository Layout

```text
config/                 pinned repositories, commits, and history windows
src/coderuleguard/      AST features, mining, review, repair, and evaluation
scripts/                data, pipeline, review, repair, evaluation, and demo CLIs
tests/                  regression tests
demo/                   browser interface and screenshot
results/                final machine-readable and human-readable results
docs/                   methodology, experiment report, and demo guide
poster/                 A1 project poster in PDF and PNG formats
```

## Main Result Files

- `rules.json/csv/md`: 61 final rules with quality and source evidence
- `bad_patterns.json/csv/md`: 31 reverse-mined candidates
- `summary.json`: dataset, thresholds, pruning, and headline metrics
- `synthetic_evaluation.json`: held-out mutation and original-source evaluation
- `history_evaluation.json`: before/after checks on real historical changes
- `qwen_repair_evaluation.json`: fixed Qwen repair evaluation
- `deterministic_repair_evaluation.json`: matching offline AST repair baseline

## Scope and Limitations

The current representation models AST co-occurrence rather than cross-file data
flow, inferred types, or call graphs. Exact directory scopes improve specificity
but leave 26 of the 61 rules without held-out mutation positives. Historical
analysis covers three repositories and a fixed commit window. A structurally
validated repair should still be evaluated with the target project's own test
suite before integration.

