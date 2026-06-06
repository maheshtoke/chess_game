import chess
import torch
import os

from model import ChessNet
from dataset import board_to_tensor

model = ChessNet()

MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "chess_model.pth"
)

model.load_state_dict(
    torch.load(MODEL_PATH)
)

model.eval()


def evaluate_position(board):

    with torch.no_grad():

        tensor = board_to_tensor(
            board
        )

        tensor = tensor.unsqueeze(0)

        score = model(
            tensor
        ).item()

    return score


def get_best_ml_move(board):

    best_move = None

    if board.turn == chess.WHITE:

        best_score = -float("inf")

        for move in board.legal_moves:

            board.push(move)

            score = evaluate_position(
                board
            )

            board.pop()

            if score > best_score:

                best_score = score
                best_move = move

    else:

        best_score = float("inf")

        for move in board.legal_moves:

            board.push(move)

            score = evaluate_position(
                board
            )

            board.pop()

            if score < best_score:

                best_score = score
                best_move = move

    return best_move