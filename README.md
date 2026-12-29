# Connect Four AI — Adversarial Search & Heuristic Evaluation

[![Tests](https://github.com/imran-mahmud-ceo/Connect-Four-Adversarial-Search-AI/actions/workflows/tests.yml/badge.svg)](https://github.com/imran-mahmud-ceo/Connect-Four-Adversarial-Search-AI/actions/workflows/tests.yml)

A command-line **Connect Four** game and AI experimentation project built around **Minimax search with Alpha-Beta pruning**. Play against an AI, compare four evaluation heuristics, run a full AI-vs-AI round-robin tournament, inspect match-level data, and regenerate the diagrams.

## Project overview

The game uses a standard 6-row × 7-column board. Players alternate dropping pieces into columns; the first player to connect four pieces horizontally, vertically, or diagonally wins.

The AI searches future moves with depth-limited Minimax. Alpha-Beta pruning skips branches that cannot change the selected Minimax decision at the current search depth. Four heuristic functions estimate the value of non-terminal board states:

| ID | Heuristic | Main idea |
|---|---|---|
| H1 | Balanced Window Count | Scores open two- and three-piece windows and penalizes opponent threats. |
| H2 | Playable Threat Priority | Gives extra weight to immediately playable winning and blocking threats. |
| H3 | Central Positional Control | Values central columns and connected patterns with central potential. |
| H4 | Tactical Hybrid with Winning-Cell Threats | Combines open-window scoring with distinct playable winning-cell threats. |

## Figures

### Board state and adversarial game tree

![Connect Four board and Minimax game tree](figures/figure_01_game_and_tree.svg)

### Search pipeline

![Minimax and Alpha-Beta search pipeline](figures/figure_05_search_pipeline.svg)

### Recorded heuristic comparison

![Heuristic score comparison](figures/figure_03_heuristic_scores.svg)

### Pairwise tournament outcomes

![Pairwise AI tournament results](figures/figure_04_pairwise_results.svg)

A sample board position is also included in [figure_02_sample_game_board.svg](figures/figure_02_sample_game_board.svg).

## Requirements

- Python **3.10 or newer**.
- Gameplay, tournaments, aggregation, tests, and SVG figure generation use only the Python standard library.
- No third-party package installation is required.

## Quick start

Clone the repository and enter the project directory:

```bash
git clone https://github.com/imran-mahmud-ceo/Connect-Four-Adversarial-Search-AI.git
cd Connect-Four-Adversarial-Search-AI
python --version
```

### Play human vs AI

Example: play as Red against H3 with a search depth of 3 plies:

```bash
python connect_four_assignment.py --human --heuristic H3 --human-colour red --depth 3
```

Available heuristics are `H1`, `H2`, `H3`, and `H4`. Choose the human colour as `red` or `yellow`. Enter a column number from `1` to `7` when prompted; enter `q` to quit. Completed games are logged locally to `results/human_vs_ai_game_log.csv`. This local gameplay log is excluded from Git.

### Run an AI-vs-AI tournament

Run 100 games for each of the six unordered heuristic pairings (600 games total):

```bash
python connect_four_assignment.py --tournament --games 100 --depth 3 --out results
```

The tournament creates a match-level CSV, heuristic summary, and experiment metadata inside `results/`.

### Validate and rebuild the supplied experiment summaries

The repository includes the fixed 600-match reference dataset in compressed CSV form. Run:

```bash
python aggregate_results.py
```

The script checks the match count, all six pairings, 100 games per pairing, and a 50/50 Red-seat balance for both heuristics. It then rebuilds the uncompressed match CSV and summary files under `results/`.

### Run tests

```bash
python -m unittest discover -s . -p "test_*.py" -v
```

### Regenerate the colour diagrams

Generate the five scalable SVG diagrams (no additional packages required):

```bash
python create_figures.py
```

## Recorded AI-vs-AI experiment

The tracked dataset contains **600 recorded matches**: 100 for each of the six heuristic pairings. Each heuristic participates in 300 matches. In each pairing, each heuristic plays Red 50 times and Yellow 50 times.

| Heuristic | Wins | Losses | Draws | Win/Loss ratio | Score |
|---|---:|---:|---:|---:|---:|
| H1 — Balanced Window Count | 93 | 159 | 48 | 0.585 | 39.00% |
| H2 — Playable Threat Priority | 114 | 109 | 77 | 1.046 | 50.83% |
| H3 — Central Positional Control | 182 | 85 | 33 | 2.141 | 66.17% |
| H4 — Tactical Hybrid with Winning-Cell Threats | 96 | 132 | 72 | 0.727 | 44.00% |

Score is calculated as:

`100 × (wins + 0.5 × draws) / games`

These are the outcomes stored in the supplied reference dataset at search depth 3. New tournaments can produce different outcomes if the search depth, implementation, or random tie-breaking seed changes. The raw recorded dataset is `results/ai_vs_ai_match_results.csv.gz`.

**Human-vs-AI results are not fabricated or pre-filled.** `results/human_vs_ai_score_sheet.csv` is a blank template. Record results only after playing actual human-vs-AI games.

## Project structure

```text
.
├── .github/
│   └── workflows/
│       └── tests.yml
├── figures/
│   ├── figure_01_game_and_tree.svg
│   ├── figure_02_sample_game_board.svg
│   ├── figure_03_heuristic_scores.svg
│   ├── figure_04_pairwise_results.svg
│   └── figure_05_search_pipeline.svg
├── results/
│   ├── ai_vs_ai_match_results.csv.gz
│   ├── experiment_metadata.json
│   ├── heuristic_summary.csv
│   ├── human_vs_ai_score_sheet.csv
│   └── pairwise_summary.csv
├── aggregate_results.py
├── connect_four_assignment.py
├── create_figures.py
├── requirements-figures.txt
├── requirements.txt
├── run_tournament_chunk.py
├── test_connect_four.py
└── VALIDATION.md
```

## Command-line options

| Option | Description |
|---|---|
| `--human` | Start one human-vs-AI game. |
| `--heuristic {H1,H2,H3,H4}` | Select the AI heuristic for human mode. |
| `--human-colour {red,yellow}` | Select the human piece colour. |
| `--tournament` | Run the AI-vs-AI round-robin tournament. |
| `--games N` | Number of games per heuristic pairing (default: 100). |
| `--depth N` | Minimax look-ahead depth in plies (default: 3; supported range: 1–8). |
| `--out DIRECTORY` | Output directory (default: `results`). |

## Validation and limitations

See [VALIDATION.md](VALIDATION.md) for test coverage and experiment-data checks. The current tests cover board initialization, gravity-based placement, horizontal/vertical/diagonal wins, and legal move selection for each heuristic. The human-vs-AI score sheet remains blank until real matches are played.

## License

No open-source license is currently included. The repository is public for viewing and learning; standard copyright restrictions apply unless a license is added.
