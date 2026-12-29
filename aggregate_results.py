from pathlib import Path
import csv
import json
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
CHUNKS = RESULTS / "chunks"


def load_chunks():
    rows = []
    for path in sorted(CHUNKS.glob("chunk_*.csv")):
        with path.open(encoding="utf-8", newline="") as stream:
            rows.extend(csv.DictReader(stream))
    return rows


def validate(rows):
    if len(rows) != 600:
        raise ValueError(f"Expected 600 match records, found {len(rows)}")
    by_pair = defaultdict(list)
    for row in rows:
        by_pair[row["pair"]].append(row)
    if len(by_pair) != 6:
        raise ValueError(f"Expected six pairings, found {len(by_pair)}")
    for pair, matches in by_pair.items():
        if len(matches) != 100:
            raise ValueError(f"{pair}: expected 100 games, found {len(matches)}")
        first, second = pair.split("_vs_")
        first_red = sum(row["red_heuristic"] == first for row in matches)
        second_red = sum(row["red_heuristic"] == second for row in matches)
        if first_red != 50 or second_red != 50:
            raise ValueError(f"{pair}: Red seat balance is {first_red}/{second_red}, expected 50/50")
    return by_pair


def main():
    rows = load_chunks()
    by_pair = validate(rows)
    fields = [
        "pair", "game_number", "red_heuristic", "yellow_heuristic",
        "winner", "winner_heuristic", "moves", "nodes", "alpha_beta_cutoffs",
    ]
    RESULTS.mkdir(parents=True, exist_ok=True)
    with (RESULTS / "ai_vs_ai_match_results.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    heuristic_stats = {
        name: {
            "wins": 0, "losses": 0, "draws": 0, "games": 0,
            "red_games": 0, "yellow_games": 0, "red_wins": 0, "yellow_wins": 0,
            "moves": 0, "nodes": 0, "cutoffs": 0,
        }
        for name in ("H1", "H2", "H3", "H4")
    }
    pair_rows = []
    for pair, matches in sorted(by_pair.items()):
        first, second = pair.split("_vs_")
        wins = {first: 0, second: 0}
        draws = 0
        for match in matches:
            winner = match["winner_heuristic"]
            if winner in wins:
                wins[winner] += 1
                loser = second if winner == first else first
                heuristic_stats[winner]["wins"] += 1
                heuristic_stats[loser]["losses"] += 1
            else:
                draws += 1
                heuristic_stats[first]["draws"] += 1
                heuristic_stats[second]["draws"] += 1
            for heuristic in (first, second):
                stats = heuristic_stats[heuristic]
                stats["games"] += 1
                stats["moves"] += int(match["moves"])
                stats["nodes"] += int(match["nodes"])
                stats["cutoffs"] += int(match["alpha_beta_cutoffs"])
            red_heuristic = match["red_heuristic"]
            yellow_heuristic = match["yellow_heuristic"]
            heuristic_stats[red_heuristic]["red_games"] += 1
            heuristic_stats[yellow_heuristic]["yellow_games"] += 1
            if winner == red_heuristic:
                heuristic_stats[red_heuristic]["red_wins"] += 1
            elif winner == yellow_heuristic:
                heuristic_stats[yellow_heuristic]["yellow_wins"] += 1

        pair_rows.append({
            "pair": pair,
            "games": len(matches),
            f"{first}_wins": wins[first],
            f"{second}_wins": wins[second],
            "draws": draws,
            f"{first}_win_loss_ratio": f"{wins[first] / wins[second]:.3f}" if wins[second] else "INF",
            f"{second}_win_loss_ratio": f"{wins[second] / wins[first]:.3f}" if wins[first] else "INF",
            "average_moves": f"{sum(int(row['moves']) for row in matches) / len(matches):.2f}",
            "average_nodes_per_game": f"{sum(int(row['nodes']) for row in matches) / len(matches):.2f}",
        })

    pair_fields = [
        "pair", "games", "H1_wins", "H2_wins", "H3_wins", "H4_wins", "draws",
        "H1_win_loss_ratio", "H2_win_loss_ratio", "H3_win_loss_ratio", "H4_win_loss_ratio",
        "average_moves", "average_nodes_per_game",
    ]
    with (RESULTS / "pairwise_summary.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=pair_fields)
        writer.writeheader()
        writer.writerows(pair_rows)

    summaries = []
    for heuristic, stats in heuristic_stats.items():
        games = stats["games"]
        score = 100 * (stats["wins"] + 0.5 * stats["draws"]) / games
        summaries.append({
            "heuristic": heuristic,
            "wins": stats["wins"],
            "losses": stats["losses"],
            "draws": stats["draws"],
            "games": games,
            "win_loss_ratio": f"{stats['wins'] / stats['losses']:.3f}" if stats["losses"] else "INF",
            "score_percentage": f"{score:.2f}",
            "red_games": stats["red_games"],
            "red_wins": stats["red_wins"],
            "yellow_games": stats["yellow_games"],
            "yellow_wins": stats["yellow_wins"],
            "average_moves_per_game": f"{stats['moves'] / games:.2f}",
            "average_nodes_per_game": f"{stats['nodes'] / games:.2f}",
            "average_alpha_beta_cutoffs_per_game": f"{stats['cutoffs'] / games:.2f}",
        })
    with (RESULTS / "heuristic_summary.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(summaries[0]))
        writer.writeheader()
        writer.writerows(summaries)

    metadata = {
        "game": "Standard Connect Four (6 rows x 7 columns)",
        "algorithm": "Depth-limited Minimax with Alpha-Beta pruning",
        "depth_plies": 3,
        "games_per_pair": 100,
        "pairings": 6,
        "total_games": 600,
        "seat_balance": "For every pairing, each heuristic played Red in 50 games and Yellow in 50 games.",
        "tie_breaking": "Reproducible seeded random selection among equally-valued root moves.",
        "heuristics": {
            "H1": "Balanced Window Count",
            "H2": "Playable Threat Priority",
            "H3": "Central Positional Control",
            "H4": "Tactical Hybrid with Winning-Cell Threats",
        },
    }
    (RESULTS / "experiment_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Validated {len(rows)} games across {len(by_pair)} pairings.")
    print("Rebuilt ai_vs_ai_match_results.csv, pairwise_summary.csv, heuristic_summary.csv, and experiment_metadata.json.")


if __name__ == "__main__":
    main()
