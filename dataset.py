import chess
import torch


piece_values = {
    "P": 1,
    "N": 3,
    "B": 3,
    "R": 5,
    "Q": 9,
    "K": 10,

    "p": -1,
    "n": -3,
    "b": -3,
    "r": -5,
    "q": -9,
    "k": -10
}


def board_to_tensor(board):

    tensor = torch.zeros(
        8,
        8
    )

    for square in chess.SQUARES:

        piece = board.piece_at(square)

        if piece:

            row = 7 - chess.square_rank(square)
            col = chess.square_file(square)

            tensor[row][col] = piece_values[
                piece.symbol()
            ]

    return tensor


def evaluate_material(board):

    score = 0

    for square in chess.SQUARES:

        piece = board.piece_at(square)

        if piece:

            score += piece_values[
                piece.symbol()
            ]

    return score / 10.0