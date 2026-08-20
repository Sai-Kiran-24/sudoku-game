import app as app_module


def test_index_route_renders_the_game_page():
    client = app_module.app.test_client()

    response = client.get('/')

    assert response.status_code == 200
    assert b'Sudoku Game' in response.data
    assert b'id="timer">00:00' in response.data
    assert b'id="hint"' in response.data
    assert b'id="dark-mode">Dark Mode' in response.data
    assert b'id="leaderboard-list"' in response.data


def test_new_route_generates_and_stores_a_puzzle(monkeypatch):
    puzzle = [[0 for _ in range(9)] for _ in range(9)]
    solution = [[1 for _ in range(9)] for _ in range(9)]
    received_clues = []

    def fake_generate_puzzle(clues):
        received_clues.append(clues)
        return puzzle, solution

    monkeypatch.setattr(app_module.sudoku_logic, 'generate_puzzle', fake_generate_puzzle)
    client = app_module.app.test_client()

    response = client.get('/new?clues=40')

    assert response.status_code == 200
    assert response.get_json() == {'puzzle': puzzle}
    assert received_clues == [40]
    assert app_module.CURRENT == {
        'puzzle': puzzle,
        'solution': solution,
        'hints_used': 0,
    }


def test_check_route_returns_an_error_before_a_game_starts():
    app_module.CURRENT['solution'] = None
    client = app_module.app.test_client()

    response = client.post('/check', json={'board': [[0] * 9 for _ in range(9)]})

    assert response.status_code == 400
    assert response.get_json() == {'error': 'No game in progress'}


def test_check_route_reports_incorrect_cells():
    solution = [[1 for _ in range(9)] for _ in range(9)]
    board = [[1 for _ in range(9)] for _ in range(9)]
    board[0][0] = 0
    board[2][4] = 0
    app_module.CURRENT['solution'] = solution
    client = app_module.app.test_client()

    response = client.post('/check', json={'board': board})

    assert response.status_code == 200
    assert response.get_json() == {'incorrect': [[0, 0], [2, 4]]}


def test_check_route_returns_no_incorrect_cells_for_the_solution():
    solution = [[1 for _ in range(9)] for _ in range(9)]
    app_module.CURRENT['solution'] = solution
    client = app_module.app.test_client()

    response = client.post('/check', json={'board': solution})

    assert response.status_code == 200
    assert response.get_json() == {'incorrect': []}


def test_hint_route_returns_and_tracks_a_hint_for_an_empty_cell():
    puzzle = [[0 for _ in range(9)] for _ in range(9)]
    solution = [[1 for _ in range(9)] for _ in range(9)]
    app_module.CURRENT.update({
        'puzzle': puzzle,
        'solution': solution,
        'hints_used': 0,
    })
    client = app_module.app.test_client()

    response = client.post('/hint', json={'board': puzzle})

    assert response.status_code == 200
    assert response.get_json() == {
        'row': 0,
        'column': 0,
        'value': 1,
        'hints_used': 1,
    }
    assert app_module.CURRENT['hints_used'] == 1


def test_hint_route_skips_prefilled_and_already_filled_cells():
    puzzle = [[0 for _ in range(9)] for _ in range(9)]
    puzzle[0][0] = 5
    solution = [[1 for _ in range(9)] for _ in range(9)]
    board = [[0 for _ in range(9)] for _ in range(9)]
    board[0][1] = 1
    app_module.CURRENT.update({
        'puzzle': puzzle,
        'solution': solution,
        'hints_used': 0,
    })
    client = app_module.app.test_client()

    response = client.post('/hint', json={'board': board})

    assert response.status_code == 200
    assert response.get_json()['row'] == 0
    assert response.get_json()['column'] == 2
    assert response.get_json()['value'] == 1


def test_hint_route_returns_an_error_without_a_game():
    app_module.CURRENT.update({
        'puzzle': None,
        'solution': None,
        'hints_used': 0,
    })
    client = app_module.app.test_client()

    response = client.post('/hint', json={'board': [[0] * 9 for _ in range(9)]})

    assert response.status_code == 400
    assert response.get_json() == {'error': 'No game in progress'}
