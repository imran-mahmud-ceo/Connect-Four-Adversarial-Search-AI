from pathlib import Path
import csv
import gzip
import json
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
MATCH_FILE = RESULTS / "ai_vs_ai_match_results.csv.gz"
HEURISTICS = {
    "H1": "Balanced Window Count",
    "H2": "Playable Threat Priority",
    "H3": "Central Positional Control",
    "H4": "Tactical Hybrid with Winning-Cell Threats",
}
PAIR_ORDER = [
    ("H1", "H2"), ("H1", "H3"), ("H1", "H4"),
    ("H2", "H3"), ("H2", "H4"), ("H3", "H4"),
]


def load_matches():
    if not MATCH_FILE.exists():
        raise FileNotFoundError(
            f"Missing {MATCH_FILE}. Download/keep the tracked compressed tournament dataset."
        )
    with gzip.open(MATCH_FILE, "rt", newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def validate_matches(rows):
    if len(rows) != 600:
        raise ValueError(f"Expected 600 match records; found {len(rows)}")
    by_pair = defaultdict(list)
    for row in rows:
        by_pair[row["pair"]].append(row)
        if row["red_heuristic"] not in HEURISTICS or row["yellow_heuristic"] not in HEURISTICS:
            raise ValueError(f"Unknown heuristic in match row: {row}")
    if set(by_pair) != {f"{a}_vs_{b}" for a, b in PAIR_ORDER}:
        raise ValueError("Dataset does not contain exactly the six expected heuristic pairings.")
    for pair, games in by_pair.items():
        if len(games) != 100:
            raise ValueError(f"{pair}: expected 100 games; found {len(games)}")
        a, b = pair.split("_vs_")
        a_red = sum(game["red_heuristic"] == a for game in games)
        b_red = sum(game["red_heuristic"] == b for game in games)
        if (a_red, b_red) != (50, 50):
            raise ValueError(f"{pair}: expected 50 Red seats per heuristic; found {a_red}/{b_red}")
    return by_pair


def write_csv(path, fieldnames, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    matches = load_matches()
    by_pair = validate_matches(matches)

    match_fields = [
        "pair", "game_number", "red_heuristic", "yellow_heuristic",
        "winner", "winner_heuristic", "moves", "nodes", "alpha_beta_cutoffs",
    ]
    write_csv(RESULTS / "ai_vs_ai_match_results.csv", match_fields, matches)

    totals = {
        h: dict(wins=0, losses=0, draws=0, games=0, red_games=0, yellow_games=0,
                red_wins=0, yellow_wins=0, moves=0, nodes=0, cutoffs=0)
        for h in HEURISTICS
    }
    pair_rows = []
    for first, second in PAIR_ORDER:
        pair = f"{first}_vs_{second}"
        games = by_pair[pair]
        wins = {first: 0, second: 0}
        draws = 0
        for game in games:
            winner = game["winner_heuristic"]
            if winner in wins:
                wins[winner] += 1
                loser = second if winner == first else first
                totals[winner]["wins"] += 1
                totals[loser]["losses"] += 1
            else:
                draws += 1
                totals[first]["draws"] += 1
                totals[second]["draws"] += 1

            red = game["red_heuristic"]
            yellow = game["yellow_heuristic"]
            totals[red]["red_games"] += 1
            totals[yellow]["yellow_games"] += 1
            if winner == red:
                totals[red]["red_wins"] += 1
            elif winner == yellow:
                totals[yellow]["yellow_wins"] += 1
            for heuristic in (first, second):
                totals[heuristic]["games"] += 1
                totals[heuristic]["moves"] += int(game["moves"])
                totals[heuristic]["nodes"] += int(game["nodes"])
                totals[heuristic]["cutoffs"] += int(game["alpha_beta_cutoffs"])

        pair_rows.append({
            "pair": pair, "games": len(games),
            f"{first}_wins": wins[first], f"{second}_wins": wins[second],
            "draws": draws,
            f"{first}_win_loss_ratio": f"{wins[first] / wins[second]:.3f}" if wins[second] else "INF",
            f"{second}_win_loss_ratio": f"{wins[second] / wins[first]:.3f}" if wins[first] else "INF",
            "average_moves": f"{sum(int(g['moves']) for g in games) / len(games):.2f}",
            "average_nodes_per_game": f"{sum(int(g['nodes']) for g in games) / len(games):.2f}",
        })

    pair_fields = [
        "pair", "games", "H1_wins", "H2_wins", "H3_wins", "H4_wins", "draws",
        "H1_win_loss_ratio", "H2_win_loss_ratio", "H3_win_loss_ratio", "H4_win_loss_ratio",
        "average_moves", "average_nodes_per_game",
    ]
    write_csv(RESULTS / "pairwise_summary.csv", pair_fields, pair_rows)

    summary_rows = []
    for heuristic, stats in totals.items():
        games = stats["games"]
        score = 100 * (stats["wins"] + 0.5 * stats["draws"]) / games
        summary_rows.append({
            "heuristic": heuristic, "wins": stats["wins"], "losses": stats["losses"],
            "draws": stats["draws"], "games": games,
            "win_loss_ratio": f"{stats['wins'] / stats['losses']:.3f}" if stats["losses"] else "INF",
            "score_percentage": f"{score:.2f}",
            "red_games": stats["red_games"], "red_wins": stats["red_wins"],
            "yellow_games": stats["yellow_games"], "yellow_wins": stats["yellow_wins"],
            "average_moves_per_game": f"{stats['moves'] / games:.2f}",
            "average_nodes_per_game": f"{stats['nodes'] / games:.2f}",
            "average_alpha_beta_cutoffs_per_game": f"{stats['cutoffs'] / games:.2f}",
        })
    write_csv(RESULTS / "heuristic_summary.csv", list(summary_rows[0]), summary_rows)

    metadata = {
        "game": "Standard Connect Four (6 rows x 7 columns)",
        "algorithm": "Depth-limited Minimax with Alpha-Beta pruning",
        "depth_plies": 3, "games_per_pair": 100, "pairings": 6, "total_games": 600,
        "seat_balance": "Within every pairing, each heuristic played Red 50 times and Yellow 50 times.",
        "tie_breaking": "Reproducible seeded selection among equally-valued root moves.",
        "heuristics": HEURISTICS,
        "human_vs_ai": "No human results are included; use the blank score sheet and record real games.",
    }
    (RESULTS / "experiment_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Validated {len(matches)} AI-vs-AI matches in six 100-game pairings.")
    print("Rebuilt the CSV match log, pairwise summary, heuristic summary, and experiment metadata.")


if __name__ == "__main__":
    main()
