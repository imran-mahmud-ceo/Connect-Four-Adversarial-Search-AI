# Validation and experiment data

## Test suite

Run:

```bash
python -m unittest discover -s . -p "test_*.py" -v
```

The tests cover empty-board initialization, gravity-based piece placement, horizontal, vertical and diagonal win detection, and legal move selection for all four heuristics.

## Recorded tournament data

The tracked AI-vs-AI dataset contains 600 match rows across six unordered pairings. Each pairing contains 100 rows and uses a balanced Red/Yellow seat rotation (50 games per heuristic in each colour). Each heuristic therefore participates in 300 matches.

To rebuild consolidated match data and summaries from the retained source chunks and run consistency assertions:

```bash
python aggregate_results.py
```

The aggregation script checks total records, pairings, games per pairing, and colour balance.

## Human-vs-AI data

`results/human_vs_ai_score_sheet.csv` is a blank template, not an experimental result. Record outcomes only after playing actual human-vs-AI games. Interactive games append a detailed local log to `results/human_vs_ai_game_log.csv`; that local log is excluded from Git.

## Reproducibility notes

Tournament outcomes depend on search depth and seeded tie-breaking. New runs may produce different results. The included summaries correspond to the recorded depth-3 dataset.