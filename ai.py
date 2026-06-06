import chess

piece_values = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 20000
}

knight_table = [
    -50,-40,-30,-30,-30,-30,-40,-50,
    -40,-20,0,0,0,0,-20,-40,
    -30,0,10,15,15,10,0,-30,
    -30,5,15,20,20,15,5,-30,
    -30,0,15,20,20,15,0,-30,
    -30,5,10,15,15,10,5,-30,
    -40,-20,0,5,5,0,-20,-40,
    -50,-40,-30,-30,-30,-30,-40,-50
]

def evaluate(board):

    if board.is_checkmate():
        if board.turn == chess.WHITE:
            return -999999
        return 999999

    if board.is_stalemate():
        return 0

    score = 0

    for square in chess.SQUARES:

        piece = board.piece_at(square)

        if piece:

            value = piece_values[piece.piece_type]

            if piece.piece_type == chess.KNIGHT:

                if piece.color == chess.WHITE:
                    value += knight_table[square]
                else:
                    value += knight_table[
                        chess.square_mirror(square)
                    ]

            if piece.color == chess.WHITE:
                score += value
            else:
                score -= value

    return score


def minimax(board, depth, alpha, beta, maximizing_player):

    if depth == 0 or board.is_game_over():
        return evaluate(board)

    if maximizing_player:

        max_eval = -float("inf")

        for move in board.legal_moves:

            board.push(move)

            evaluation = minimax(
                board,
                depth - 1,
                alpha,
                beta,
                False
            )

            board.pop()

            max_eval = max(max_eval, evaluation)
            alpha = max(alpha, evaluation)

            if beta <= alpha:
                break

        return max_eval

    else:

        min_eval = float("inf")

        for move in board.legal_moves:

            board.push(move)

            evaluation = minimax(
                board,
                depth - 1,
                alpha,
                beta,
                True
            )

            board.pop()

            min_eval = min(min_eval, evaluation)
            beta = min(beta, evaluation)

            if beta <= alpha:
                break

        return min_eval


def get_best_move(board, depth):

    best_move = None

    if board.turn == chess.WHITE:

        best_score = -float("inf")

        for move in board.legal_moves:

            board.push(move)

            score = minimax(
                board,
                depth - 1,
                -float("inf"),
                float("inf"),
                False
            )

            board.pop()

            if score > best_score:
                best_score = score
                best_move = move

    else:

        best_score = float("inf")

        for move in board.legal_moves:

            board.push(move)

            score = minimax(
                board,
                depth - 1,
                -float("inf"),
                float("inf"),
                True
            )

            board.pop()

            if score < best_score:
                best_score = score
                best_move = move

    return best_move