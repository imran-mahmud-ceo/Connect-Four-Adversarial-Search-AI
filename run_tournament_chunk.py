from pathlib import Path
import argparse
import csv
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import connect_four_assignment as game


def main():
    parser = argparse.ArgumentParser(description="Run a reproducible slice of each heuristic pairing.")
    parser.add_argument("--start", type=int, required=True, help="Zero-based starting game index within each pair")
    parser.add_argument("--count", type=int, default=10, help="Games to run per pair")
    parser.add_argument("--depth", type=int, default=3)
    parser.add_argument("--out", type=Path, default=Path("results/chunks"))
    args = parser.parse_args()
    if args.start < 0 or args.count < 1:
        parser.error("--start must be >= 0 and --count must be >= 1")
    args.out.mkdir(parents=True, exist_ok=True)
    rows = []
    names = list(game.HEURISTICS)
    for i, first in enumerate(names):
        for second in names[i + 1:]:
            for index in range(args.start, args.start + args.count):
                red, yellow = (first, second) if index % 2 == 0 else (second, first)
                seed = 4383 + (i * 4 + names.index(second)) * 100 + index
                result = game.play_ai_game(red, yellow, args.depth, seed)
                winner = "Draw" if result["winner"] == game.EMPTY else game.PLAYER_NAME[result["winner"]]
                winner_heuristic = "Draw" if winner == "Draw" else (red if result["winner"] == game.RED else yellow)
                rows.append({
                    "pair": f"{first}_vs_{second}", "game_number": index + 1,
                    "red_heuristic": red, "yellow_heuristic": yellow,
                    "winner": winner, "winner_heuristic": winner_heuristic,
                    "moves": result["moves"], "nodes": result["nodes"],
                    "alpha_beta_cutoffs": result["cutoffs"],
                })
    output = args.out / f"chunk_{args.start + 1:03d}_{args.start + args.count:03d}.csv"
    fields = list(rows[0])
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {len(rows)} match records to {output}")


if __name__ == "__main__":
    main()
