"""Connect Four AI: Minimax, Alpha-Beta pruning, and four heuristic evaluators.

Standard 6x7 Connect Four with human-vs-AI play, AI tournaments, and CSV results.
Python standard library only.
"""
from __future__ import annotations
import argparse
import csv
import json
import random
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

ROWS, COLS = 6, 7
EMPTY, RED, YELLOW = 0, 1, 2
WIN_SCORE = 1_000_000
MOVE_ORDER = (3, 2, 4, 1, 5, 0, 6)
PLAYER_NAME = {RED: "Red", YELLOW: "Yellow"}

# Every group of four consecutive cells in horizontal, vertical, and diagonal axes.
WINDOWS: tuple[tuple[tuple[int, int], ...], ...]
def _make_windows():
    out = []
    for r in range(ROWS):
        for c in range(COLS - 3):
            out.append(tuple((r, c + k) for k in range(4)))
    for r in range(ROWS - 3):
        for c in range(COLS):
            out.append(tuple((r + k, c) for k in range(4)))
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            out.append(tuple((r + k, c + k) for k in range(4)))
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            out.append(tuple((r - k, c + k) for k in range(4)))
    return tuple(out)
WINDOWS = _make_windows()

Board = list[list[int]]


def new_board() -> Board:
    return [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]


def valid_moves(board: Board) -> list[int]:
    return [c for c in MOVE_ORDER if board[0][c] == EMPTY]


def drop_piece(board: Board, col: int, player: int) -> tuple[Board, tuple[int, int]]:
    if not 0 <= col < COLS or board[0][col] != EMPTY:
        raise ValueError(f"Column {col + 1} is full or invalid.")
    child = [row[:] for row in board]
    for r in range(ROWS - 1, -1, -1):
        if child[r][col] == EMPTY:
            child[r][col] = player
            return child, (r, col)
    raise ValueError("No available cell in selected column.")


def is_win_from(board: Board, player: int, row: int, col: int) -> bool:
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
        count = 1
        for sign in (-1, 1):
            rr, cc = row + sign * dr, col + sign * dc
            while 0 <= rr < ROWS and 0 <= cc < COLS and board[rr][cc] == player:
                count += 1
                rr += sign * dr
                cc += sign * dc
        if count >= 4:
            return True
    return False


def is_full(board: Board) -> bool:
    return all(board[0][c] != EMPTY for c in range(COLS))


def opponent(player: int) -> int:
    return YELLOW if player == RED else RED


def _window_counts(board: Board, player: int, window) -> tuple[int, int, list[tuple[int, int]]]:
    own = 0
    opp = 0
    empty_cells = []
    other = opponent(player)
    for r, c in window:
        value = board[r][c]
        if value == player:
            own += 1
        elif value == other:
            opp += 1
        else:
            empty_cells.append((r, c))
    return own, opp, empty_cells


def _is_playable_empty(board: Board, r: int, c: int) -> bool:
    return r == ROWS - 1 or board[r + 1][c] != EMPTY


def _immediate_winning_moves(board: Board, player: int) -> int:
    """Count distinct one-move winning cells without copying the board."""
    winning_cells = set()
    for window in WINDOWS:
        own, opp, empties = _window_counts(board, player, window)
        if own == 3 and opp == 0 and len(empties) == 1:
            r, c = empties[0]
            if _is_playable_empty(board, r, c):
                winning_cells.add((r, c))
    return len(winning_cells)


def heuristic_h1(board: Board, player: int) -> int:
    """H1 - Balanced window count: rewards open two/three-in-a-row patterns."""
    score = 0
    center_col = COLS // 2
    score += 8 * sum(1 for r in range(ROWS) if board[r][center_col] == player)
    for window in WINDOWS:
        own, opp, empties = _window_counts(board, player, window)
        if opp == 0:
            if own == 3 and len(empties) == 1:
                score += 120
            elif own == 2 and len(empties) == 2:
                score += 18
            elif own == 1 and len(empties) == 3:
                score += 2
        elif own == 0:
            if opp == 3 and len(empties) == 1:
                score -= 135
            elif opp == 2 and len(empties) == 2:
                score -= 20
    return score


def heuristic_h2(board: Board, player: int) -> int:
    """H2 - Threat-focused: gives priority to immediately playable winning threats."""
    score = 6 * sum(1 for r in range(ROWS) if board[r][COLS // 2] == player)
    for window in WINDOWS:
        own, opp, empties = _window_counts(board, player, window)
        if opp == 0:
            if own == 3 and len(empties) == 1:
                r, c = empties[0]
                score += 260 if _is_playable_empty(board, r, c) else 65
            elif own == 2 and len(empties) == 2:
                score += 22
            elif own == 1 and len(empties) == 3:
                score += 1
        elif own == 0:
            if opp == 3 and len(empties) == 1:
                r, c = empties[0]
                score -= 310 if _is_playable_empty(board, r, c) else 80
            elif opp == 2 and len(empties) == 2:
                score -= 24
    return score


def heuristic_h3(board: Board, player: int) -> int:
    """H3 - Positional: emphasizes central columns and connected patterns."""
    column_weights = (1, 2, 3, 5, 3, 2, 1)
    score = 0
    for r in range(ROWS):
        for c in range(COLS):
            if board[r][c] == player:
                score += 5 * column_weights[c]
            elif board[r][c] == opponent(player):
                score -= 5 * column_weights[c]
    for window in WINDOWS:
        own, opp, empties = _window_counts(board, player, window)
        center_factor = 1 + (sum(3 - abs(c - 3) for _, c in window) // 4)
        if opp == 0:
            if own == 3 and len(empties) == 1:
                score += 16 * center_factor
            elif own == 2 and len(empties) == 2:
                score += 4 * center_factor
        elif own == 0:
            if opp == 3 and len(empties) == 1:
                score -= 18 * center_factor
            elif opp == 2 and len(empties) == 2:
                score -= 5 * center_factor
    return score


def heuristic_h4(board: Board, player: int) -> int:
    """H4 - Tactical hybrid: open windows, playable threats, and distinct winning cells."""
    score = 12 * sum(1 for r in range(ROWS) if board[r][COLS // 2] == player)
    own_winning_cells = set()
    opp_winning_cells = set()
    for window in WINDOWS:
        own, opp, empties = _window_counts(board, player, window)
        if opp == 0:
            if own == 3 and len(empties) == 1:
                r, c = empties[0]
                if _is_playable_empty(board, r, c):
                    own_winning_cells.add((r, c))
                    score += 430
                else:
                    score += 90
            elif own == 2 and len(empties) == 2:
                score += 34
            elif own == 1 and len(empties) == 3:
                score += 2
        elif own == 0:
            if opp == 3 and len(empties) == 1:
                r, c = empties[0]
                if _is_playable_empty(board, r, c):
                    opp_winning_cells.add((r, c))
                    score -= 500
                else:
                    score -= 110
            elif opp == 2 and len(empties) == 2:
                score -= 38
    score += 260 * len(own_winning_cells)
    score -= 320 * len(opp_winning_cells)
    return score


HEURISTICS: dict[str, Callable[[Board, int], int]] = {
    "H1": heuristic_h1,
    "H2": heuristic_h2,
    "H3": heuristic_h3,
    "H4": heuristic_h4,
}
HEURISTIC_NAMES = {
    "H1": "Balanced Window Count",
    "H2": "Playable Threat Priority",
    "H3": "Central Positional Control",
    "H4": "Tactical Hybrid with Winning-Cell Threats",
}


@dataclass
class SearchStats:
    nodes: int = 0
    cutoffs: int = 0


def alpha_beta(board: Board, to_move: int, root_player: int, depth: int,
               alpha: float, beta: float, last_move: tuple[int, int, int] | None,
               ply: int, heuristic: Callable[[Board, int], int], stats: SearchStats) -> int:
    stats.nodes += 1
    if last_move is not None:
        last_player, last_row, last_col = last_move
        if is_win_from(board, last_player, last_row, last_col):
            return WIN_SCORE - ply if last_player == root_player else -WIN_SCORE + ply
    if depth == 0 or is_full(board):
        return heuristic(board, root_player)

    moves = valid_moves(board)
    if to_move == root_player:  # MAX node
        value = -10**12
        for col in moves:
            child, (r, c) = drop_piece(board, col, to_move)
            value = max(value, alpha_beta(child, opponent(to_move), root_player,
                                          depth - 1, alpha, beta,
                                          (to_move, r, c), ply + 1, heuristic, stats))
            alpha = max(alpha, value)
            if alpha >= beta:
                stats.cutoffs += 1
                break
        return int(value)
    else:  # MIN node
        value = 10**12
        for col in moves:
            child, (r, c) = drop_piece(board, col, to_move)
            value = min(value, alpha_beta(child, opponent(to_move), root_player,
                                          depth - 1, alpha, beta,
                                          (to_move, r, c), ply + 1, heuristic, stats))
            beta = min(beta, value)
            if alpha >= beta:
                stats.cutoffs += 1
                break
        return int(value)


def choose_move(board: Board, player: int, heuristic_name: str, depth: int = 3,
                return_stats: bool = False, rng: random.Random | None = None):
    heuristic = HEURISTICS[heuristic_name]
    stats = SearchStats()
    best_col = None
    best_moves = []
    best_value = -10**12
    alpha = -10**12
    for col in valid_moves(board):
        child, (r, c) = drop_piece(board, col, player)
        value = alpha_beta(child, opponent(player), player, depth - 1,
                           alpha, 10**12, (player, r, c), 1,
                           heuristic, stats)
        if value > best_value:
            best_value, best_col = value, col
            best_moves = [col]
        elif value == best_value:
            best_moves.append(col)
        alpha = max(alpha, best_value)
    if best_col is None:
        raise RuntimeError("No legal move available.")
    if rng is not None and len(best_moves) > 1:
        best_col = rng.choice(best_moves)
    if return_stats:
        return best_col, int(best_value), stats
    return best_col


def play_ai_game(red_h: str, yellow_h: str, depth: int = 3, rng_seed: int = 4383) -> dict:
    board = new_board()
    to_move = RED
    move_count = 0
    nodes = cutoffs = 0
    rng = random.Random(rng_seed)
    while True:
        heuristic = red_h if to_move == RED else yellow_h
        col, _, stats = choose_move(board, to_move, heuristic, depth, True, rng)
        nodes += stats.nodes
        cutoffs += stats.cutoffs
        board, (r, c) = drop_piece(board, col, to_move)
        move_count += 1
        if is_win_from(board, to_move, r, c):
            winner = to_move
            break
        if is_full(board):
            winner = EMPTY
            break
        to_move = opponent(to_move)
    return {
        "winner": winner,
        "red_heuristic": red_h,
        "yellow_heuristic": yellow_h,
        "red_result": "W" if winner == RED else ("D" if winner == EMPTY else "L"),
        "yellow_result": "W" if winner == YELLOW else ("D" if winner == EMPTY else "L"),
        "moves": move_count,
        "nodes": nodes,
        "cutoffs": cutoffs,
        "board": board,
    }


def run_tournament(output_dir: Path, games_per_pair: int = 100, depth: int = 3, seed: int = 4383):
    output_dir.mkdir(parents=True, exist_ok=True)
    names = list(HEURISTICS.keys())
    match_rows = []
    aggregate = {h: {"wins": 0, "losses": 0, "draws": 0, "games": 0,
                    "red_wins": 0, "yellow_wins": 0, "moves_total": 0,
                    "nodes_total": 0, "cutoffs_total": 0} for h in names}
    started = time.time()
    for i, h_a in enumerate(names):
        for h_b in names[i + 1:]:
            pair_red_wins = pair_yellow_wins = pair_draws = 0
            for game_index in range(games_per_pair):
                if game_index % 2 == 0:
                    red_h, yellow_h = h_a, h_b
                else:
                    red_h, yellow_h = h_b, h_a
                game_seed = seed + (i * 4 + names.index(h_b)) * games_per_pair + game_index
                result = play_ai_game(red_h, yellow_h, depth, game_seed)
                if result["winner"] == RED:
                    pair_red_wins += 1
                    aggregate[red_h]["wins"] += 1
                    aggregate[yellow_h]["losses"] += 1
                    aggregate[red_h]["red_wins"] += 1
                elif result["winner"] == YELLOW:
                    pair_yellow_wins += 1
                    aggregate[yellow_h]["wins"] += 1
                    aggregate[red_h]["losses"] += 1
                    aggregate[yellow_h]["yellow_wins"] += 1
                else:
                    pair_draws += 1
                    aggregate[red_h]["draws"] += 1
                    aggregate[yellow_h]["draws"] += 1
                for h in (red_h, yellow_h):
                    aggregate[h]["games"] += 1
                    aggregate[h]["moves_total"] += result["moves"]
                    aggregate[h]["nodes_total"] += result["nodes"]
                    aggregate[h]["cutoffs_total"] += result["cutoffs"]
                match_rows.append({
                    "pair": f"{h_a}_vs_{h_b}", "game_number": game_index + 1,
                    "red_heuristic": red_h, "yellow_heuristic": yellow_h,
                    "winner": "Draw" if result["winner"] == EMPTY else PLAYER_NAME[result["winner"]],
                    "winner_heuristic": "Draw" if result["winner"] == EMPTY else (red_h if result["winner"] == RED else yellow_h),
                    "moves": result["moves"], "nodes": result["nodes"], "alpha_beta_cutoffs": result["cutoffs"],
                })
            a_wins = sum(1 for row in match_rows[-games_per_pair:] if row["winner_heuristic"] == h_a)
            b_wins = sum(1 for row in match_rows[-games_per_pair:] if row["winner_heuristic"] == h_b)
            print(f"{h_a} vs {h_b}: {a_wins}-{b_wins}-{pair_draws}", flush=True)
    elapsed = time.time() - started

    match_path = output_dir / "ai_vs_ai_match_results.csv"
    fieldnames = ["pair", "game_number", "red_heuristic", "yellow_heuristic", "winner",
                  "winner_heuristic", "moves", "nodes", "alpha_beta_cutoffs"]
    with match_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(match_rows)

    agg_path = output_dir / "heuristic_summary.csv"
    with agg_path.open("w", newline="", encoding="utf-8") as f:
        fields = ["heuristic", "description", "wins", "losses", "draws", "games", "win_loss_ratio",
                  "score_percentage", "red_wins", "yellow_wins", "average_moves", "average_search_nodes",
                  "average_alpha_beta_cutoffs"]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for h in names:
            s = aggregate[h]
            ratio = (s["wins"] / s["losses"]) if s["losses"] else ("INF" if s["wins"] else 0)
            score_pct = 100.0 * (s["wins"] + 0.5 * s["draws"]) / s["games"] if s["games"] else 0
            writer.writerow({
                "heuristic": h, "description": HEURISTIC_NAMES[h],
                "wins": s["wins"], "losses": s["losses"], "draws": s["draws"], "games": s["games"],
                "win_loss_ratio": ratio, "score_percentage": f"{score_pct:.2f}",
                "red_wins": s["red_wins"], "yellow_wins": s["yellow_wins"],
                "average_moves": f"{s['moves_total'] / s['games']:.2f}",
                "average_search_nodes": f"{s['nodes_total'] / s['games']:.2f}",
                "average_alpha_beta_cutoffs": f"{s['cutoffs_total'] / s['games']:.2f}",
            })
    metadata = {
        "game": "Standard Connect Four (6 rows x 7 columns)",
        "algorithm": "Depth-limited Minimax with Alpha-Beta pruning",
        "depth_plies": depth,
        "games_per_pair": games_per_pair,
        "pairings": 6,
        "total_games": games_per_pair * 6,
        "colour_balance": "Each pair has equal games with H_A as Red and H_B as Red where possible.",
        "seed": seed,
        "runtime_seconds": round(elapsed, 3),
        "heuristics": HEURISTIC_NAMES,
        "python_version": sys.version.split()[0],
    }
    (output_dir / "experiment_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return match_path, agg_path, metadata


def render_console(board: Board):
    print("  " + "   ".join(str(i + 1) for i in range(COLS)))
    print("+---" * COLS + "+")
    for row in board:
        print("| " + " | ".join("R" if x == RED else ("Y" if x == YELLOW else " ") for x in row) + " |")
        print("+---" * COLS + "+")


def play_human_game(heuristic_name: str, human_player: int, depth: int, log_path: Path):
    board = new_board()
    to_move = RED
    move_number = 0
    log_rows = []
    print(f"\nHuman vs AI | AI heuristic: {heuristic_name} | Search depth: {depth} plies")
    print(f"You are {PLAYER_NAME[human_player]}; AI is {PLAYER_NAME[opponent(human_player)]}.")
    while True:
        render_console(board)
        if to_move == human_player:
            while True:
                raw = input("Choose a column (1-7): ").strip()
                if raw.lower() in {"q", "quit", "exit"}:
                    print("Game stopped before a result was recorded.")
                    return
                try:
                    col = int(raw) - 1
                    if col not in valid_moves(board):
                        print("Invalid/full column. Select another column.")
                        continue
                    break
                except ValueError:
                    print("Enter a number from 1 to 7, or q to quit.")
        else:
            col = choose_move(board, to_move, heuristic_name, depth)
            print(f"AI chooses column {col + 1}.")
        board, (r, c) = drop_piece(board, col, to_move)
        move_number += 1
        log_rows.append({"move_number": move_number, "player": "Human" if to_move == human_player else "AI",
                         "piece": PLAYER_NAME[to_move], "column": col + 1})
        if is_win_from(board, to_move, r, c):
            render_console(board)
            outcome = "Human Win" if to_move == human_player else "AI Win"
            print(outcome)
            break
        if is_full(board):
            render_console(board)
            outcome = "Draw"
            print(outcome)
            break
        to_move = opponent(to_move)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not log_path.exists()
    with log_path.open("a", newline="", encoding="utf-8") as f:
        fields = ["timestamp", "heuristic", "depth_plies", "human_colour", "outcome", "moves", "move_number", "player", "piece", "column"]
        writer = csv.DictWriter(f, fieldnames=fields)
        if write_header:
            writer.writeheader()
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        for row in log_rows:
            writer.writerow({"timestamp": timestamp, "heuristic": heuristic_name, "depth_plies": depth,
                             "human_colour": PLAYER_NAME[human_player], "outcome": outcome,
                             "moves": move_number, **row})


def main():
    parser = argparse.ArgumentParser(description="Connect Four Adversarial Search AI")
    parser.add_argument("--tournament", action="store_true", help="Run the AI-vs-AI round-robin tournament")
    parser.add_argument("--games", type=int, default=100, help="Games per unordered heuristic pair (default: 100)")
    parser.add_argument("--depth", type=int, default=3, help="Minimax look-ahead depth in plies (default: 3)")
    parser.add_argument("--out", type=Path, default=Path("results"), help="Output folder")
    parser.add_argument("--human", action="store_true", help="Play one human-vs-AI match")
    parser.add_argument("--heuristic", choices=list(HEURISTICS), help="AI heuristic for human mode")
    parser.add_argument("--human-colour", choices=["red", "yellow"], default="red")
    args = parser.parse_args()
    if not 1 <= args.depth <= 8:
        parser.error("--depth must be between 1 and 8")
    if args.tournament:
        paths = run_tournament(args.out, args.games, args.depth)
        print(f"Saved: {paths[0]}\nSaved: {paths[1]}")
    elif args.human:
        if not args.heuristic:
            parser.error("--human requires --heuristic H1/H2/H3/H4")
        human_player = RED if args.human_colour == "red" else YELLOW
        play_human_game(args.heuristic, human_player, args.depth, args.out / "human_vs_ai_game_log.csv")
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
