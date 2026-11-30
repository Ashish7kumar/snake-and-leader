"""
main.py – Entry point for Snake and Ladder game.

Usage
-----
# Interactive (default)
python main.py

# With a custom config file
python main.py --config config/board_config_small.json

# Skip "Press Enter" prompts (useful for Docker / CI)
python main.py --auto

# Predefined player names
python main.py --players Alice Bob Charlie

# All options combined
python main.py --config config/board_config.json --players Alice Bob --auto
"""

import argparse
import sys

from src.board import Board
from src.dice import Dice
from src.game import Game
from src.ladder import Ladder
from src.player import Player
from src.snake import Snake


# ------------------------------------------------------------------ #
#  Default board (fallback when config file is absent)
# ------------------------------------------------------------------ #

_DEFAULT_SNAKES = [
    (97, 78), (95, 56), (88, 24), (62, 19),
    (48, 26), (36, 6),  (32, 10), (17, 3),
]

_DEFAULT_LADDERS = [
    (1, 38), (4, 14),  (9, 31),  (20, 45),
    (28, 84), (40, 59), (51, 67), (63, 81), (71, 91),
]


def _build_default_board(size: int = 100) -> Board:
    board = Board(size=size)
    for head, tail in _DEFAULT_SNAKES:
        board.add_snake(Snake(head, tail))
    for bottom, top in _DEFAULT_LADDERS:
        board.add_ladder(Ladder(bottom, top))
    return board


# ------------------------------------------------------------------ #
#  Player setup
# ------------------------------------------------------------------ #

_TOKENS = ["P1", "P2", "P3", "P4"]


def _collect_players(names: list[str]) -> list[Player]:
    """Validate names and build Player objects; one token per player."""
    # Use map to strip names, filter to drop empty strings
    clean = list(filter(None, map(str.strip, names)))
    if len(clean) < 2:
        raise ValueError("At least 2 non-empty player names are required")
    if len(clean) > 4:
        raise ValueError("Maximum 4 players are supported")
    return [Player(name, _TOKENS[i]) for i, name in enumerate(clean)]


def _prompt_players() -> list[Player]:
    """Interactively ask the user for player count and names."""
    try:
        raw = input("Enter number of players (2–4): ").strip()
        count = int(raw)
        if not 2 <= count <= 4:
            raise ValueError(f"Must be between 2 and 4, got {count}")
        names: list[str] = []
        for i in range(count):
            name = input(f"  Name for Player {i + 1}: ").strip()
            names.append(name or f"Player{i + 1}")
        return _collect_players(names)
    except (ValueError, EOFError) as exc:
        print(f"  Input error: {exc}. Falling back to default players.")
        return _collect_players(["Alice", "Bob"])


# ------------------------------------------------------------------ #
#  Argument parsing
# ------------------------------------------------------------------ #

def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="snake-ladder",
        description="Console-based Snake and Ladder – Python OOP demo",
    )
    parser.add_argument(
        "--config",
        default="config/board_config.json",
        help="Path to board JSON configuration file (default: config/board_config.json)",
    )
    parser.add_argument(
        "--players",
        nargs="+",
        metavar="NAME",
        help="Player names, e.g. --players Alice Bob",
    )
    parser.add_argument(
        "--auto",
        action="store_true",
        help="Auto-play: skip 'Press Enter' prompts",
    )
    parser.add_argument(
        "--no-board",
        action="store_true",
        help="Hide the visual board grid at game start",
    )
    return parser.parse_args()


# ------------------------------------------------------------------ #
#  Main
# ------------------------------------------------------------------ #

def main() -> int:
    """
    Entry point.  Returns exit code (0 = success, 1 = error).

    Demonstrates: try / except / else / finally, exception chaining.
    """
    args = _parse_args()

    # ── Load board ────────────────────────────────────────────────── #
    try:
        board = Board.from_config(args.config)
        print(f"Loaded configuration from: {args.config}")
    except FileNotFoundError:
        print(
            f"Config file not found: {args.config!r}. "
            "Using built-in default configuration."
        )
        board = _build_default_board()
    except (ValueError, OSError) as exc:
        print(f"Error loading config: {exc}\nUsing built-in default configuration.")
        board = _build_default_board()

    # ── Setup players ─────────────────────────────────────────────── #
    try:
        if args.players:
            players = _collect_players(args.players)
        else:
            players = _prompt_players()
    except ValueError as exc:
        print(f"Player setup error: {exc}")
        return 1

    # ── Run game ──────────────────────────────────────────────────── #
    dice = Dice(faces=6)
    game = Game(board, players, dice)

    try:
        game.start(
            auto_play=args.auto,
            show_board=not args.no_board,
        )
    except KeyboardInterrupt:
        print("\n\nGame interrupted. Goodbye!")
        return 0
    except Exception as exc:  # unexpected errors
        print(f"\nUnexpected error: {exc}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
