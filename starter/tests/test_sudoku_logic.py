import sudoku_logic
import pytest


def test_deep_copy_creates_an_independent_board():
    board = [[1, 2], [3, 4]]

    copied = sudoku_logic.deep_copy(board)
    copied[0][0] = 9

    assert board[0][0] == 1
    assert copied[0][0] == 9


def test_create_empty_board_returns_a_9_by_9_board_of_zeros():
    board = sudoku_logic.create_empty_board()

    assert len(board) == sudoku_logic.SIZE
    assert all(len(row) == sudoku_logic.SIZE for row in board)
    assert all(cell == sudoku_logic.EMPTY for row in board for cell in row)


def test_is_safe_rejects_row_column_and_box_conflicts():
    board = sudoku_logic.create_empty_board()
    board[0][0] = 1
    board[1][1] = 2
    board[1][2] = 3

    assert sudoku_logic.is_safe(board, 0, 1, 1) is False
    assert sudoku_logic.is_safe(board, 2, 1, 2) is False
    assert sudoku_logic.is_safe(board, 2, 2, 3) is False
    assert sudoku_logic.is_safe(board, 0, 1, 4) is True


def test_fill_board_completes_an_empty_board():
    board = sudoku_logic.create_empty_board()

    assert sudoku_logic.fill_board(board) is True
    assert all(1 <= cell <= sudoku_logic.SIZE for row in board for cell in row)
    assert all(len(set(row)) == sudoku_logic.SIZE for row in board)
    assert all(
        len({board[row][column] for row in range(sudoku_logic.SIZE)})
        == sudoku_logic.SIZE
        for column in range(sudoku_logic.SIZE)
    )


def test_solve_board_returns_a_solution_without_mutating_the_puzzle():
    puzzle = [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ]
    original = sudoku_logic.deep_copy(puzzle)

    solved = sudoku_logic.solve_board(puzzle)

    assert solved is not None
    assert puzzle == original
    assert sudoku_logic.count_solutions(solved) == 1


def test_count_solutions_stops_at_two_solutions():
    board = sudoku_logic.create_empty_board()

    assert sudoku_logic.count_solutions(board, limit=2) == 2
    assert board == sudoku_logic.create_empty_board()


def test_count_solutions_identifies_a_unique_puzzle():
    puzzle = [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ]

    assert sudoku_logic.count_solutions(puzzle) == 1


def test_remove_cells_leaves_the_requested_number_of_clues():
    board = sudoku_logic.create_empty_board()
    sudoku_logic.fill_board(board)

    sudoku_logic.remove_cells(board, clues=35)

    assert sum(cell != sudoku_logic.EMPTY for row in board for cell in row) == 35


def test_generate_puzzle_returns_matching_puzzle_and_complete_solution():
    puzzle, solution = sudoku_logic.generate_puzzle(clues=35)

    assert len(puzzle) == sudoku_logic.SIZE
    assert all(len(row) == sudoku_logic.SIZE for row in puzzle)
    assert all(1 <= cell <= sudoku_logic.SIZE for row in solution for cell in row)
    assert sum(cell != sudoku_logic.EMPTY for row in puzzle for cell in row) == 35
    assert all(
        puzzle[row][column] == sudoku_logic.EMPTY
        or puzzle[row][column] == solution[row][column]
        for row in range(sudoku_logic.SIZE)
        for column in range(sudoku_logic.SIZE)
    )
    assert sudoku_logic.count_solutions(puzzle) == 1


@pytest.mark.parametrize('clues', [30, 35, 40])
def test_generated_puzzle_has_exactly_one_solution(clues):
    puzzle, solution = sudoku_logic.generate_puzzle(clues)

    assert sudoku_logic.count_solutions(puzzle) == 1
    assert all(
        puzzle[row][column] == sudoku_logic.EMPTY
        or puzzle[row][column] == solution[row][column]
        for row in range(sudoku_logic.SIZE)
        for column in range(sudoku_logic.SIZE)
    )
