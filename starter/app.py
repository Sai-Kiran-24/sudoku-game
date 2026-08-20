from flask import Flask, render_template, jsonify, request
import sudoku_logic

app = Flask(__name__)

CURRENT = {
    "puzzle": None,
    "solution": None,
    "hints_used": 0,
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/new")
def new_game():
    difficulty = request.args.get("difficulty")

    if difficulty:
        try:
            puzzle, solution = sudoku_logic.generate_by_difficulty(difficulty)
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
    else:
        clues = int(request.args.get("clues", 35))
        puzzle, solution = sudoku_logic.generate_puzzle(clues)

    CURRENT["puzzle"] = puzzle
    CURRENT["solution"] = solution
    CURRENT["hints_used"] = 0

    return jsonify({"puzzle": puzzle})


@app.route("/hint", methods=["POST"])
def get_hint():
    data = request.json or {}
    board = data.get("board")
    puzzle = CURRENT.get("puzzle")
    solution = CURRENT.get("solution")

    if puzzle is None or solution is None:
        return jsonify({"error": "No game in progress"}), 400

    for row in range(sudoku_logic.SIZE):
        for col in range(sudoku_logic.SIZE):
            if puzzle[row][col] == sudoku_logic.EMPTY and board[row][col] == sudoku_logic.EMPTY:
                CURRENT["hints_used"] += 1
                return jsonify({
                    "row": row,
                    "column": col,
                    "value": solution[row][col],
                    "hints_used": CURRENT["hints_used"],
                })

    return jsonify({"error": "No empty cells available for a hint"}), 400


@app.route("/check", methods=["POST"])
def check_solution():
    data = request.json
    board = data.get("board")
    solution = CURRENT.get("solution")

    if solution is None:
        return jsonify({"error": "No game in progress"}), 400

    incorrect = []

    for i in range(sudoku_logic.SIZE):
        for j in range(sudoku_logic.SIZE):
            if board[i][j] != solution[i][j]:
                incorrect.append([i, j])

    return jsonify({"incorrect": incorrect})


if __name__ == "__main__":
    app.run(debug=True)