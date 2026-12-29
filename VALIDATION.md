# Validation and experiment data

## Automated tests

Run the suite with:

```bash
python -m unittest discover -s . -p "test_*.py" -v
```

The tests cover board initialization, gravity-based piece placement, horizontal/vertical/diagonal win detection, and legal move selection for all four heuristics. GitHub Actions runs the tests on Python 3.10, 3.11, and 3.12.

## Recorded AI-vs-AI dataset

The fixed reference dataset is stored at `results/ai_vs_ai_match_results.csv.gz`. Rebuild the uncompressed 600-row match CSV, pairwise summary, heuristic summary, and experiment metadata with:

```bash
python aggregate_results.py
```

The aggregation script checks 600 rows, six unordered pairings, 100 games per pairing, and a 50/50 Red-seat balance for the two heuristics in every pairing.

## Human-vs-AI results

`results/human_vs_ai_score_sheet.csv` is a blank template, not a set of experimental results. Record only outcomes from actual human-vs-AI games. Interactive play writes a local move log to `results/human_vs_ai_game_log.csv`; this local log is excluded from Git.

## Figures

The five scalable vector diagrams are stored in `figures/`. Regenerate them from the tracked results and metadata with:

```bash
python create_figures.py
```

The SVG generator uses only the Python standard library.

## Reproducibility notes

The included results are a fixed reference experiment using depth-limited Minimax at three plies with seeded tie-breaking. New tournaments may produce different outcomes if the search depth, seed, or implementation changes.
