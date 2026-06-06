from flask import Flask, render_template, request, jsonify
import chess

try:
    from ai import get_best_move
except ImportError:
    def get_best_move(board, depth): return list(board.legal_moves)[0] if board.legal_moves else None

try:
    from ml_ai import get_best_ml_move
except ImportError:
    def get_best_ml_move(board): return list(board.legal_moves)[0] if board.legal_moves else None

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/move", methods=["POST"])
def move():
    data = request.json
    if not data:
        return jsonify({"error": "Invalid request data"}), 400

    # Read state directly from client to prevent session/reload desync
    client_fen = data.get("fen")
    difficulty = data.get("difficulty", "Advanced")
    player_move_uci = data.get("move")

    # Initialize board from the client's exact state
    if client_fen:
        board = chess.Board(client_fen)
    else:
        board = chess.Board()

    # Verify and execute human move if provided
    if player_move_uci:
        try:
            move = chess.Move.from_uci(player_move_uci)
            if move in board.legal_moves:
                board.push(move)
            else:
                # Fallback: check if it's an implicit promotion
                promo_move = chess.Move.from_uci(player_move_uci + "q")
                if promo_move in board.legal_moves:
                    board.push(promo_move)
        except Exception:
            pass

    # state after human move
    if board.is_game_over():
        return jsonify({
            "ai_move": None,
            "game_over": True,
            "checkmate": board.is_checkmate(),
            "stalemate": board.is_stalemate() or board.is_insufficient_material() or board.is_fivefold_repetition(),
            "fen": board.fen()
        })

    # Calculate AI Move
    ai_move = None
    if difficulty == "ML AI":
        try:
            ai_move = get_best_ml_move(board)
        except Exception as e:
            print(f"ML AI Error: {e}")
            if board.legal_moves:
                ai_move = list(board.legal_moves)[0]
    else:
        depth_map = {
            "Beginner": 1,
            "Intermediate": 2,
            "Advanced": 3,
            "Expert": 4,
            "Master": 4 # Capped at 4 to prevent HTTP gateway timeouts
        }
        depth = depth_map.get(difficulty, 3)
        try:
            ai_move = get_best_move(board, depth)
        except Exception as e:
            print(f"Minimax AI Error: {e}")
            if board.legal_moves:
                ai_move = list(board.legal_moves)[0]

    # Execute AI move if one exists
    if ai_move:
        board.push(ai_move)
        return jsonify({
            "ai_move": ai_move.uci(),
            "game_over": board.is_game_over(),
            "checkmate": board.is_checkmate(),
            "stalemate": board.is_stalemate() or board.is_insufficient_material(),
            "fen": board.fen()
        })

    return jsonify({
        "ai_move": None,
        "game_over": board.is_game_over(),
        "checkmate": board.is_checkmate(),
        "stalemate": board.is_stalemate(),
        "fen": board.fen()
    })

if __name__ == "__main__":
    app.run(debug=True)