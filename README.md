# Connect Four AI — Adversarial Search & Heuristic Evaluation

[![Tests](https://github.com/imran-mahmud-ceo/Connect-Four-Adversarial-Search-AI/actions/workflows/tests.yml/badge.svg)](https://github.com/imran-mahmud-ceo/Connect-Four-Adversarial-Search-AI/actions/workflows/tests.yml)

A reproducible, command-line **Connect Four** implementation that compares four AI evaluation strategies using **depth-limited Minimax with Alpha-Beta pruning**. Play against an AI, run AI-vs-AI tournaments, inspect search metrics, and regenerate the included experiment figures.

## Features

- Standard 6×7 Connect Four rules, gravity-based moves, and horizontal, vertical, and diagonal win detection.
- Minimax adversarial search with Alpha-Beta pruning and configurable look-ahead depth.
- Four interchangeable heuristic evaluators:
  - **H1 — Balanced Window Count:** evaluates open lines and penalizes opponent threats.
  - **H2 — Playable Threat Priority:** prioritizes immediate playable wins and blocks.
  - **H3 — Central Positional Control:** values central-column control and connected patterns.
  - **H4 — Tactical Hybrid with Winning-Cell Threats:** combines open-window evaluation with distinct playable winning-cell threats.
- Human-vs-AI terminal gameplay and AI-vs-AI round-robin tournaments.
- CSV logs, per-pair summaries, aggregate heuristic summaries, experiment metadata, and colour figures.
- Unit tests and GitHub Actions CI.

## Requirements

- Python **3.10+**.
- Gameplay, tournaments, aggregation, and tests use only the Python standard library.
- Matplotlib is optional and only needed to regenerate figures.

## Quick start

```bash
git clone https://github.com/imran-mahmud-ceo/Connect-Four-Adversarial-Search-AI.git
cd Connect-Four-Adversarial-Search-AI
python --version
```

No installation is required for the core game.

### Play against AI

```bash
python connect_four_assignment.py --human --heuristic H3 --human-colour red --depth 3
```

Choose `H1`, `H2`, `H3`, or `H4`, and choose `red` or `yellow` as the human colour. Enter a column from **1 to 7** when prompted; enter `q` to quit. Completed games are appended to `results/human_vs_ai_game_log.csv` locally (the log is ignored by Git).

### Run the AI tournament

Run 100 games for each of the six unordered heuristic pairings (600 games total):

```bash
python connect_four_assignment.py --tournament --games 100 --depth 3 --out results
```

The tournament writes match-level records, heuristic summaries, and experiment metadata into `results/`.

### Rebuild the included experiment summaries

The repository tracks the ten source chunks for the recorded tournament. Rebuild consolidated CSVs and validate pair counts/colour balance with:

```bash
python aggregate_results.py
```

### Run tests

```bash
python -m unittest discover -s . -p "test_*.py" -v
```

### Regenerate colour figures (optional)

```bash
python -m pip install -r requirements-figures.txt
python create_figures.py
```

## Included AI-vs-AI experiment

The included dataset contains **600 recorded matches**: 100 matches for each of the six heuristic pairings. Each heuristic participates in 300 matches. Within every pairing, Red/Yellow seats are balanced (50 games per heuristic in each colour).

| Heuristic | Wins | Losses | Draws | Win/Loss ratio | Score |
|---|---:|---:|---:|---:|---:|
| H1 — Balanced Window Count | 93 | 159 | 48 | 0.585 | 39.00% |
| H2 — Playable Threat Priority | 114 | 109 | 77 | 1.046 | 50.83% |
| H3 — Central Positional Control | 182 | 85 | 33 | 2.141 | 66.17% |
| H4 — Tactical Hybrid with Winning-Cell Threats | 96 | 132 | 72 | 0.727 | 44.00% |

Score is `(wins + 0.5 × draws) / games × 100`. These are the outcomes in the supplied recorded experiment at depth 3. Newly executed tournaments may differ if search depth, seed, implementation, or settings change.

**Human-vs-AI results are not pre-filled.** `results/human_vs_ai_score_sheet.csv` is a blank template. Record only outcomes from actual human games.

## Project structure

```text
.
├── .github/workflows/tests.yml
├── connect_four_assignment.py
├── run_tournament_chunk.py
├── aggregate_results.py
├── test_connect_four.py
├── create_figures.py
├── requirements.txt
├── requirements-figures.txt
├── VALIDATION.md
├── figures/
└── results/
    ├── ai_vs_ai_match_results.csv
    ├── pairwise_summary.csv
    ├── heuristic_summary.csv
    ├── experiment_metadata.json
    ├── human_vs_ai_score_sheet.csv
    └── chunks/
```

## Command-line options

| Option | Description |
|---|---|
| `--human` | Play one human-vs-AI game |
| `--heuristic {H1,H2,H3,H4}` | Select the AI heuristic in human mode |
| `--human-colour {red,yellow}` | Select the human piece colour |
| `--tournament` | Run the AI-vs-AI round-robin tournament |
| `--games N` | Games per heuristic pairing (default: 100) |
| `--depth N` | Minimax look-ahead depth in plies (default: 3) |
| `--out DIRECTORY` | Output directory (default: `results`) |

## Reproducibility and validation

See [VALIDATION.md](VALIDATION.md) for test coverage, experiment checks, and interpretation notes. The core project has no third-party runtime dependencies.

## Figures

Run `python create_figures.py` to generate five colour diagrams under `figures/`. The PNGs are generated artifacts and are not required to run gameplay, tournaments, or tests.

## License

No open-source license is currently attached. Standard copyright restrictions apply unless a license is added; contact the repository owner for reuse permission.
