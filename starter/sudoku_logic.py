import copy
import random

SIZE = 9
EMPTY = 0

DIFFICULTY_CLUES = {
    "easy": 40,
    "medium": 35,
    "hard": 30,
}


def deep_copy(board):
    return copy.deepcopy(board)


def create_empty_board():
    return [[EMPTY for _ in range(SIZE)] for _ in range(SIZE)]


def is_safe(board, row, col, num):
    for x in range(SIZE):
        if board[row][x] == num or board[x][col] == num:
            return False

    start_row = row - row % 3
    start_col = col - col % 3

    for i in range(3):
        for j in range(3):
            if board[start_row + i][start_col + j] == num:
                return False

    return True


def fill_board(board):
    for row in range(SIZE):
        for col in range(SIZE):
            if board[row][col] == EMPTY:
                numbers = list(range(1, SIZE + 1))
                random.shuffle(numbers)

                for num in numbers:
                    if is_safe(board, row, col, num):
                        board[row][col] = num

                        if fill_board(board):
                            return True

                        board[row][col] = EMPTY

                return False

    return True


def solve_board(board):
    board = deep_copy(board)

    def solve():
        for row in range(SIZE):
            for col in range(SIZE):
                if board[row][col] == EMPTY:
                    for num in range(1, 10):
                        if is_safe(board, row, col, num):
                            board[row][col] = num

                            if solve():
                                return True

                            board[row][col] = EMPTY

                    return False

        return True

    if solve():
        return board

    return None


def count_solutions(board, limit=2):
    board = deep_copy(board)
    count = 0

    def solve():
        nonlocal count

        if count >= limit:
            return

        for row in range(SIZE):
            for col in range(SIZE):
                if board[row][col] == EMPTY:
                    for num in range(1, 10):
                        if is_safe(board, row, col, num):
                            board[row][col] = num
                            solve()
                            board[row][col] = EMPTY

                            if count >= limit:
                                return

                    return

        count += 1

    solve()
    return count


def remove_cells(board, clues):
    cells = [(r, c) for r in range(SIZE) for c in range(SIZE)]
    random.shuffle(cells)

    target_remove = SIZE * SIZE - clues

    for row, col in cells:
        if target_remove <= 0:
            break

        backup = board[row][col]
        board[row][col] = EMPTY

        if count_solutions(board) == 1:
            target_remove -= 1
        else:
            board[row][col] = backup


def generate_puzzle(clues=35):
    if clues < 17 or clues > 81:
        raise ValueError("Clues must be between 17 and 81.")

    board = create_empty_board()
    fill_board(board)

    solution = deep_copy(board)

    remove_cells(board, clues)

    return board, solution


def generate_by_difficulty(difficulty):
    difficulty = difficulty.lower()

    if difficulty not in DIFFICULTY_CLUES:
        raise ValueError("Difficulty must be Easy, Medium, or Hard.")

    return generate_puzzle(DIFFICULTY_CLUES[difficulty])