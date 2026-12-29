import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import connect_four_assignment as c


class ConnectFourTests(unittest.TestCase):
    def test_new_board_is_empty(self):
        board = c.new_board()
        self.assertEqual(len(board), 6)
        self.assertTrue(all(cell == c.EMPTY for row in board for cell in row))

    def test_drop_piece_uses_lowest_empty_cell(self):
        board = c.new_board()
        board, position = c.drop_piece(board, 3, c.RED)
        self.assertEqual(position, (5, 3))
        board, position = c.drop_piece(board, 3, c.YELLOW)
        self.assertEqual(position, (4, 3))

    def test_horizontal_win(self):
        board = c.new_board()
        for col in range(4):
            board, _ = c.drop_piece(board, col, c.RED)
        self.assertTrue(c.is_win_from(board, c.RED, 5, 3))

    def test_vertical_win(self):
        board = c.new_board()
        for _ in range(4):
            board, _ = c.drop_piece(board, 2, c.RED)
        self.assertTrue(c.is_win_from(board, c.RED, 2, 2))

    def test_diagonal_win(self):
        board = c.new_board()
        sequence = [
            (0, c.RED), (1, c.YELLOW), (1, c.RED),
            (2, c.YELLOW), (2, c.YELLOW), (2, c.RED),
            (3, c.YELLOW), (3, c.YELLOW), (3, c.YELLOW), (3, c.RED),
        ]
        for col, player in sequence:
            board, _ = c.drop_piece(board, col, player)
        self.assertTrue(c.is_win_from(board, c.RED, 2, 3))

    def test_each_heuristic_returns_a_legal_move(self):
        board = c.new_board()
        for heuristic in c.HEURISTICS:
            with self.subTest(heuristic=heuristic):
                self.assertIn(c.choose_move(board, c.RED, heuristic, depth=2), range(7))


if __name__ == "__main__":
    unittest.main(verbosity=2)
