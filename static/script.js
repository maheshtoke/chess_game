let game = new Chess();
let board = null;
let difficulty = "Advanced";
let isEngineThinking = false;

function setDifficulty(level, element) {
    difficulty = level;
    document.getElementById("difficulty-label").innerText = "Difficulty: " + level;
    
    // Manage active UI classes
    document.querySelectorAll('.diff-btn').forEach(btn => btn.classList.remove('active'));
    if(element) element.classList.add('active');
}

function updateGameStatus() {
    let statusText = "";
    if (game.in_checkmate()) {
        statusText = game.turn() === 'w' ? "Game Over! Black wins." : "Game Over! White wins.";
    } else if (game.in_draw() || game.in_stalemate()) {
        statusText = "Game Over! Draw/Stalemate.";
    } else if (game.in_check()) {
        statusText = (game.turn() === 'w' ? "White" : "Black") + " is in Check!";
    } else {
        statusText = (game.turn() === 'w' ? "White" : "Black") + " to Move";
    }
    document.getElementById("status").innerText = statusText;
    updateMoveHistoryAndCaptured();
}

function updateMoveHistoryAndCaptured() {
    // Generate clean Move history text
    let history = game.history({ verbose: true });
    let movesHTML = "";
    for (let i = 0; i < history.length; i += 2) {
        let moveNum = Math.floor(i / 2) + 1;
        let whiteMove = history[i].san;
        let blackMove = history[i+1] ? history[i+1].san : "";
        movesHTML += `${moveNum}. ${whiteMove} &nbsp;&nbsp; ${blackMove}<br>`;
    }
    document.getElementById("moves").innerHTML = movesHTML;

    // Dynamically calculate captured pieces based on standard piece complements
    const startingInventory = { p: 8, n: 2, b: 2, r: 2, q: 1 };
    let currentInventory = { w: { p:0, n:0, b:0, r:0, q:0 }, b: { p:0, n:0, b:0, r:0, q:0 } };

    game.board().forEach(row => {
        row.forEach(piece => {
            if (piece && piece.type !== 'k') {
                currentInventory[piece.color][piece.type]++;
            }
        });
    });

    let whiteCapturedHTML = "White Captured: ";
    let blackCapturedHTML = "Black Captured: ";

    Object.keys(startingInventory).forEach(type => {
        let missingWhitePieces = startingInventory[type] - currentInventory['w'][type];
        if (missingWhitePieces > 0) blackCapturedHTML += type.toUpperCase().repeat(missingWhitePieces) + " ";
        
        let missingBlackPieces = startingInventory[type] - currentInventory['b'][type];
        if (missingBlackPieces > 0) whiteCapturedHTML += type.toUpperCase().repeat(missingBlackPieces) + " ";
    });

    document.getElementById("whiteCaptured").innerHTML = whiteCapturedHTML;
    document.getElementById("blackCaptured").innerHTML = blackCapturedHTML;
}

function onDragStart(source, piece, position, orientation) {
    // Lock down user inputs if the AI is processing a turn or the game is complete
    if (game.game_over() || isEngineThinking || piece.search(/^b/) !== -1) {
        return false;
    }
}

function onDrop(source, target) {
    // Try to register move as standard queen promotion if moving to back rank
    let isPromotion = (source.charAt(1) === '7' && target.charAt(1) === '8') || 
                      (source.charAt(1) === '2' && target.charAt(1) === '1');
    
    let moveOptions = { from: source, to: target };
    if (isPromotion) moveOptions.promotion = 'q';

    let move = game.move(moveOptions);

    if (move === null) return 'snapback';

    updateGameStatus();
    sendMoveToBackend(move.from + move.to + (move.promotion ? move.promotion : ""));
}

function sendMoveToBackend(uciMove) {
    isEngineThinking = true;
    document.getElementById("loader").style.display = "block";

    fetch('/move', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            move: uciMove,
            difficulty: difficulty,
            fen: game.fen() // Keeping the server fully synched
        })
    })
    .then(res => res.json())
    .then(data => {
        isEngineThinking = false;
        document.getElementById("loader").style.display = "none";

        if (data.ai_move) {
            // Securely execute AI's chosen move sequence
            let fromSquare = data.ai_move.substring(0, 2);
            let toSquare = data.ai_move.substring(2, 4);
            let promo = data.ai_move.length === 5 ? data.ai_move.substring(4, 5) : undefined;

            game.move({ from: fromSquare, to: toSquare, promotion: promo });
            board.position(game.fen());
            updateGameStatus();
        } else if (data.fen) {
            // Keep frontend fully synchronized with backend calculations
            game.load(data.fen);
            board.position(game.fen());
            updateGameStatus();
        }

        if (data.checkmate) {
            setTimeout(() => { alert(game.turn() === 'w' ? "😢 You Lose!" : "🏆 You Win!"); }, 200);
        } else if (data.stalemate) {
            setTimeout(() => { alert("🤝 Draw / Stalemate!"); }, 200);
        }
    })
    .catch(err => {
        console.error("Engine communication error:", err);
        isEngineThinking = false;
        document.getElementById("loader").style.display = "none";
    });
}

function newGame() {
    game = new Chess();
    board.position('start');
    updateGameStatus();
}

function undoMove() {
    if (isEngineThinking) return;
    // Step backward over both the AI and human turns
    game.undo();
    game.undo();
    board.position(game.fen());
    updateGameStatus();
}

// Instantiate Chessboard configuration parameters
board = Chessboard('board', {
    draggable: true,
    position: 'start',
    pieceTheme: 'https://chessboardjs.com/img/chesspieces/wikipedia/{piece}.png',
    onDragStart: onDragStart,
    onDrop: onDrop,
    onSnapEnd: function() { board.position(game.fen()); }
});

updateGameStatus();