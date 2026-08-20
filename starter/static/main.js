// Client-side rendering and interaction for the Flask-backed Sudoku
const SIZE = 9;
const LEADERBOARD_KEY = 'sudokuLeaderboard';
let puzzle = [];
let elapsedSeconds = 0;
let timerInterval = null;
let currentDifficulty = 'medium';
let hintsUsed = 0;
let gameSolved = false;

function formatTime(totalSeconds) {
  const minutes = Math.floor(totalSeconds / 60).toString().padStart(2, '0');
  const seconds = (totalSeconds % 60).toString().padStart(2, '0');
  return `${minutes}:${seconds}`;
}

function updateTimer() {
  document.getElementById('timer').innerText = formatTime(elapsedSeconds);
}

function resetTimer() {
  clearInterval(timerInterval);
  timerInterval = null;
  elapsedSeconds = 0;
  updateTimer();
}

function startTimer() {
  resetTimer();
  timerInterval = setInterval(() => {
    elapsedSeconds++;
    updateTimer();
  }, 1000);
}

function stopTimer() {
  clearInterval(timerInterval);
  timerInterval = null;
}

function getLeaderboard() {
  try {
    const scores = JSON.parse(localStorage.getItem(LEADERBOARD_KEY) || '[]');
    return Array.isArray(scores) ? scores : [];
  } catch (error) {
    return [];
  }
}

function renderLeaderboard() {
  const list = document.getElementById('leaderboard-list');
  const scores = getLeaderboard();
  list.innerHTML = '';

  if (scores.length === 0) {
    list.innerText = 'No scores yet.';
    return;
  }

  const table = document.createElement('table');
  table.innerHTML = '<thead><tr><th>#</th><th>Name</th><th>Time</th><th>Difficulty</th><th>Hints</th></tr></thead>';
  const body = document.createElement('tbody');
  scores.forEach((score, index) => {
    const row = document.createElement('tr');
    [index + 1, score.name, formatTime(score.time), score.difficulty, score.hintsUsed].forEach((value) => {
      const cell = document.createElement('td');
      cell.innerText = value;
      row.appendChild(cell);
    });
    body.appendChild(row);
  });
  table.appendChild(body);
  list.appendChild(table);
}

function recordScore() {
  const enteredName = window.prompt('You solved it! Enter your name:', 'Player');
  const name = (enteredName || '').trim() || 'Anonymous';
  const scores = getLeaderboard();
  scores.push({
    name,
    time: elapsedSeconds,
    difficulty: currentDifficulty,
    hintsUsed,
  });
  scores.sort((first, second) => first.time - second.time);
  const topScores = scores.slice(0, 10);
  try {
    localStorage.setItem(LEADERBOARD_KEY, JSON.stringify(topScores));
  } catch (error) {
    // The current score remains visible even when storage is unavailable.
  }
  renderLeaderboard();
}

function createBoardElement() {
  const boardDiv = document.getElementById('sudoku-board');
  boardDiv.innerHTML = '';
  for (let i = 0; i < SIZE; i++) {
    const rowDiv = document.createElement('div');
    rowDiv.className = 'sudoku-row';
    for (let j = 0; j < SIZE; j++) {
      const input = document.createElement('input');
      input.type = 'text';
      input.maxLength = 1;
      input.className = 'sudoku-cell';
      input.dataset.row = i;
      input.dataset.col = j;
      input.addEventListener('input', (e) => {
        const val = e.target.value.replace(/[^1-9]/g, '');
        e.target.value = val;
      });
      rowDiv.appendChild(input);
    }
    boardDiv.appendChild(rowDiv);
  }
}

function renderPuzzle(puz) {
  puzzle = puz;
  createBoardElement();
  const boardDiv = document.getElementById('sudoku-board');
  const inputs = boardDiv.getElementsByTagName('input');
  for (let i = 0; i < SIZE; i++) {
    for (let j = 0; j < SIZE; j++) {
      const idx = i * SIZE + j;
      const val = puzzle[i][j];
      const inp = inputs[idx];
      if (val !== 0) {
        inp.value = val;
        inp.disabled = true;
        inp.className += ' prefilled';
      } else {
        inp.value = '';
        inp.disabled = false;
      }
    }
  }
  hintsUsed = 0;
  gameSolved = false;
  document.getElementById('hint-count').innerText = 'Hints used: 0';
}

async function newGame() {
  resetTimer();
  gameSolved = false;
  const difficulty =
    document.getElementById('difficulty').value;
  currentDifficulty = difficulty;

  const res = await fetch(`/new?difficulty=${difficulty}`);
  const data = await res.json();

  if (data.error) {
    document.getElementById('message').innerText = data.error;
    return;
  }

  renderPuzzle(data.puzzle);
  startTimer();

  document.getElementById('message').innerText =
    data.difficulty ? `${data.difficulty.toUpperCase()} puzzle` : '';
}

function getCurrentBoard(inputs) {
  const board = [];
  for (let i = 0; i < SIZE; i++) {
    board[i] = [];
    for (let j = 0; j < SIZE; j++) {
      const idx = i * SIZE + j;
      const val = inputs[idx].value;
      board[i][j] = val ? parseInt(val, 10) : 0;
    }
  }
  return board;
}

async function requestHint() {
  const inputs = document.getElementById('sudoku-board').getElementsByTagName('input');
  const res = await fetch('/hint', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({board: getCurrentBoard(inputs)})
  });
  const data = await res.json();
  const msg = document.getElementById('message');
  if (data.error) {
    msg.style.color = '#d32f2f';
    msg.innerText = data.error;
    return;
  }

  const index = data.row * SIZE + data.column;
  const input = inputs[index];
  input.value = data.value;
  input.disabled = true;
  input.className = 'sudoku-cell hinted';
  hintsUsed = data.hints_used;
  document.getElementById('hint-count').innerText = `Hints used: ${data.hints_used}`;
  msg.style.color = '#388e3c';
  msg.innerText = 'Hint added.';
}

async function checkSolution() {
  const boardDiv = document.getElementById('sudoku-board');
  const inputs = boardDiv.getElementsByTagName('input');
  const board = [];
  for (let i = 0; i < SIZE; i++) {
    board[i] = [];
    for (let j = 0; j < SIZE; j++) {
      const idx = i * SIZE + j;
      const val = inputs[idx].value;
      board[i][j] = val ? parseInt(val, 10) : 0;
    }
  }
  const res = await fetch('/check', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({board})
  });
  const data = await res.json();
  const msg = document.getElementById('message');
  if (data.error) {
    msg.style.color = '#d32f2f';
    msg.innerText = data.error;
    return;
  }
  const incorrect = new Set(data.incorrect.map(x => x[0]*SIZE + x[1]));
  for (let idx = 0; idx < inputs.length; idx++) {
    const inp = inputs[idx];
    if (inp.disabled) continue;
    inp.className = 'sudoku-cell';
    if (incorrect.has(idx)) {
      inp.className = 'sudoku-cell incorrect';
    }
  }
  if (incorrect.size === 0) {
    if (!gameSolved) {
      stopTimer();
      gameSolved = true;
      recordScore();
    }
    msg.style.color = '#388e3c';
    msg.innerText = 'Congratulations! You solved it!';
  } else {
    msg.style.color = '#d32f2f';
    msg.innerText = 'Some cells are incorrect.';
  }
}

// Wire buttons
window.addEventListener('load', () => {
  renderLeaderboard();
  document.getElementById('new-game').addEventListener('click', newGame);
  document.getElementById('check-solution').addEventListener('click', checkSolution);
  document.getElementById('hint').addEventListener('click', requestHint);
  document.getElementById('dark-mode').addEventListener('click', () => {
    const enabled = document.body.classList.toggle('dark-mode');
    document.getElementById('dark-mode').innerText = enabled ? 'Light Mode' : 'Dark Mode';
  });
  // initialize
  newGame();
});