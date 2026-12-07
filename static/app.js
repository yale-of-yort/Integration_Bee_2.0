// The browser side of Integral Rush.
// It shows screens and passes messages to and from the server.
// All the game rules (checking answers, scores) live in Python on the server.

// ---------- What this browser remembers ----------
let socket = null;      // the open connection to the server, or null
let myName = "";
let players = [];       // both names, in the order the server sent them
let target = 0;         // first to this many points wins
let currentRound = 0;

// A shortcut: byId("home") finds <section id="home">.
function byId(id) {
  return document.getElementById(id);
}

// ---------- Screens ----------
// Show the screen with this id and hide all the others.
function showScreen(id) {
  for (const screen of document.querySelectorAll(".screen")) {
    screen.hidden = screen.id !== id;
  }
}

function goHome(message) {
  closeSocket();
  byId("home-message").textContent = message;
  showScreen("home");
}

// ---------- Talking to the server ----------
// Open a new connection and send `firstMessage` as soon as it is ready.
function connect(firstMessage) {
  closeSocket();
  // https pages must use a secure WebSocket (wss), http pages use ws
  const protocol = location.protocol === "https:" ? "wss://" : "ws://";
  const newSocket = new WebSocket(protocol + location.host + "/ws");
  socket = newSocket;

  newSocket.onopen = function () {
    send(firstMessage);
  };
  newSocket.onmessage = function (event) {
    handleMessage(JSON.parse(event.data));
  };
  newSocket.onclose = function () {
    // Only complain if we didn't close it ourselves
    if (socket === newSocket) {
      goHome("Lost connection to the server.");
    }
  };
}

function closeSocket() {
  if (socket !== null) {
    const oldSocket = socket;
    socket = null;          // set this first so onclose knows we meant it
    oldSocket.close();
  }
}

function send(message) {
  socket.send(JSON.stringify(message));
}

// ---------- Handling messages from the server ----------
function handleMessage(message) {
  if (message.type === "room_created") {
    byId("room-code").textContent = message.code;
    showScreen("waiting");
  } else if (message.type === "match_start") {
    players = message.players;
    target = message.target;
    byId("last-point").textContent = "";
    showScreen("race");
  } else if (message.type === "round") {
    showRound(message);
  } else if (message.type === "answer_result") {
    showAnswerResult(message.result);
  } else if (message.type === "point") {
    showPoint(message);
  } else if (message.type === "match_over") {
    showResults(message);
  } else if (message.type === "opponent_left") {
    goHome("Your opponent left the match.");
  } else if (message.type === "error") {
    goHome(message.message);
  }
}

function showRound(message) {
  currentRound = message.round;
  showScores(message.scores);
  byId("round-label").textContent = "Round " + message.round + " · first to " + target;

  // The prompt may contain math between \( and \): renderMathInElement draws it.
  byId("prompt").textContent = message.problem.prompt;
  renderMathInElement(byId("prompt"));

  // The integral itself, drawn big in "display" mode.
  if (message.problem.latex === "") {
    byId("integral").textContent = "";
  } else {
    katex.render(message.problem.latex, byId("integral"), { displayMode: true, throwOnError: false });
  }

  byId("feedback").textContent = "";
  byId("answer-input").value = "";
  byId("answer-input").focus();
}

// Write "ana 2" on the left and "1 ben" on the right, highlighting you.
function showScores(scores) {
  const left = byId("score-left");
  const right = byId("score-right");
  left.textContent = players[0] + "  " + scores[players[0]];
  right.textContent = scores[players[1]] + "  " + players[1];
  left.classList.toggle("you", players[0] === myName);
  right.classList.toggle("you", players[1] === myName);
}

function showAnswerResult(result) {
  if (result === "incorrect") {
    byId("feedback").textContent = "Not quite, keep going!";
  } else {
    byId("feedback").textContent = "Couldn't read that. Try something like pi/4 or sqrt(2).";
  }
  byId("answer-input").select();  // highlight it so you can retype quickly
}

function showPoint(message) {
  showScores(message.scores);
  let who = message.player + " solved it!";
  if (message.player === myName) {
    who = "You solved it!";
  }
  // Text first, then the answer drawn as math right after it.
  const line = byId("last-point");
  line.textContent = who + " The answer was ";
  const answerMath = document.createElement("span");
  katex.render(message.answer_latex, answerMath, { throwOnError: false });
  line.appendChild(answerMath);
}

function showResults(message) {
  if (message.winner === myName) {
    byId("winner-text").textContent = "You win!";
  } else {
    byId("winner-text").textContent = message.winner + " wins!";
  }
  byId("final-score").textContent =
    players[0] + "  " + message.scores[players[0]] + " : " + message.scores[players[1]] + "  " + players[1];
  showScreen("results");
}

// ---------- Buttons ----------
// Returns the typed name, or "" (with a message) if it's empty.
function readName() {
  const name = byId("name-input").value.trim();
  if (name === "") {
    byId("home-message").textContent = "Type your name first.";
  }
  return name;
}

byId("create-button").addEventListener("click", function () {
  myName = readName();
  if (myName === "") return;
  const chosenTarget = Number(byId("target-select").value);
  connect({ type: "create_room", name: myName, target: chosenTarget });
});

byId("join-button").addEventListener("click", function () {
  myName = readName();
  if (myName === "") return;
  const code = byId("code-input").value.trim().toUpperCase();
  connect({ type: "join_room", name: myName, code: code });
});

byId("answer-form").addEventListener("submit", function (event) {
  event.preventDefault();  // stop the browser from reloading the page
  const text = byId("answer-input").value.trim();
  if (text === "") return;
  send({ type: "answer", text: text, round: currentRound });
});

// Every "Cancel" / "Back to home" button does the same thing.
for (const button of document.querySelectorAll(".home-button")) {
  button.addEventListener("click", function () {
    goHome("");
  });
}
