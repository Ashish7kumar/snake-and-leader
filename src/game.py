"""
game.py – Game class (main controller) for Snake and Ladder.

Demonstrates: classes, decorators, generators, map/filter/reduce,
              file handling, exception handling (try/except/else/finally),
              control flow, collections.
"""

import os
from functools import wraps, reduce

from src.board import Board
from src.player import Player
from src.dice import Dice


# ------------------------------------------------------------------ #
#  Decorator: announce whose turn it is
# ------------------------------------------------------------------ #

def announce_turn(func):
    """Print a turn header before executing a player's turn."""
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        player = self._players[self._current_idx]
        print(f"\n{'─' * 55}")
        print(f"  {player.name}'s turn  |  position: {player.position}")
        print(f"{'─' * 55}")
        return func(self, *args, **kwargs)
    return wrapper


# ------------------------------------------------------------------ #
#  Game class
# ------------------------------------------------------------------ #

class Game:
    """
    Orchestrates a full Snake and Ladder game session.

    Responsibilities
    ----------------
    * Manage the turn cycle (generator).
    * Roll the dice, move the current player, apply board effects.
    * Detect the winner.
    * Display live standings and end-of-game statistics.
    * Write the game log to a file.
    """

    def __init__(
        self,
        board: Board,
        players: list[Player],
        dice: Dice | None = None,
    ):
        if len(players) < 2:
            raise ValueError("At least 2 players are required to start a game")
        self._board = board
        self._players = list(players)
        self._dice = dice or Dice()
        self._current_idx: int = 0
        self._winner: Player | None = None
        self._turn_count: int = 0
        self._log: list[str] = []

    # ------------------------------------------------------------------ #
    #  Turn generator
    # ------------------------------------------------------------------ #

    def _turn_cycle(self):
        """
        Infinite generator that cycles through players in order.
        Stops yielding once a winner is found.
        """
        while self._winner is None:
            yield self._players[self._current_idx]

    # ------------------------------------------------------------------ #
    #  Single-turn logic
    # ------------------------------------------------------------------ #

    @announce_turn
    def _play_turn(self) -> bool:
        """
        Execute one turn for the current player.

        Returns True if the game is over, False otherwise.
        """
        player = self._players[self._current_idx]

        # Roll dice
        roll = self._dice.roll()
        print(f"  Rolled: {roll}")

        # Move player
        moved = player.move(roll, self._board.size)

        if not moved:
            msg = (
                f"  Cannot move! Roll of {roll} would overshoot "
                f"position {self._board.size}. Staying at {player.position}."
            )
            print(msg)
            log_line = (
                f"Turn {self._turn_count + 1:>4}: {player.name:<12} "
                f"rolled {roll} - overshoot (at {player.position})"
            )
        else:
            print(f"  Moved to {player.position}")

            # Check snakes / ladders
            new_pos, event = self._board.get_new_position(player.position)
            if event:
                print(f"  {event}")
                player.position = new_pos

            log_line = (
                f"Turn {self._turn_count + 1:>4}: {player.name:<12} "
                f"rolled {roll} -> position {player.position}"
            )

        self._log.append(log_line)
        self._turn_count += 1

        # Check winner
        if player.has_won(self._board.size):
            self._winner = player
            print(f"\n  *** {player.name.upper()} WINS THE GAME! ***")
            return True

        # Advance to next player
        self._current_idx = (self._current_idx + 1) % len(self._players)
        return False

    # ------------------------------------------------------------------ #
    #  Display helpers
    # ------------------------------------------------------------------ #

    def _display_standings(self) -> None:
        """Print current player standings sorted by position descending."""
        sorted_players = sorted(self._players, key=lambda p: p.position, reverse=True)
        print("\n  Standings:")
        for rank, p in enumerate(sorted_players, start=1):
            print(f"    {rank}. {p.name:<12} - {p.position:>3}")

    def _display_header(self) -> None:
        """Print game introduction and board summary."""
        print("\n" + "=" * 55)
        print(f"{'  SNAKE AND LADDER':^55}")
        print("=" * 55)
        print(f"  Board size : {self._board.size} cells")
        print(f"  Players    : {', '.join(p.name for p in self._players)}")
        print(f"  Snakes     : {len(self._board.snakes)}")
        print(f"  Ladders    : {len(self._board.ladders)}")

        summary = self._board.summary_dataframe()
        if not summary.empty:
            # Use map to format each row as "from->to"
            snakes_txt = ", ".join(
                map(
                    lambda r: f"{int(r['from'])}->{int(r['to'])}",
                    summary[summary["type"] == "Snake"].to_dict("records"),
                )
            )
            ladders_txt = ", ".join(
                map(
                    lambda r: f"{int(r['from'])}->{int(r['to'])}",
                    summary[summary["type"] == "Ladder"].to_dict("records"),
                )
            )
            if snakes_txt:
                print(f"\n  Snakes  : {snakes_txt}")
            if ladders_txt:
                print(f"  Ladders : {ladders_txt}")

        print("=" * 55)

    # ------------------------------------------------------------------ #
    #  Public interface: start the game
    # ------------------------------------------------------------------ #

    def start(self, auto_play: bool = False, show_board: bool = True) -> None:
        """
        Run the main game loop.

        Parameters
        ----------
        auto_play  : skip the "Press Enter" prompt (useful for Docker / CI).
        show_board : display the visual grid at the start.
        """
        self._display_header()

        if show_board:
            self._board.display(
                {p.token: p.position for p in self._players}
            )

        print("  Game starting ...\n")

        # Use the turn generator
        for _ in self._turn_cycle():
            if not auto_play:
                current = self._players[self._current_idx]
                try:
                    input(f"  Press Enter to roll for {current.name} ...")
                except EOFError:
                    pass   # non-interactive pipe (Docker default)

            game_over = self._play_turn()
            if not game_over:
                self._display_standings()
            else:
                break

        self._end_game()

    # ------------------------------------------------------------------ #
    #  End-game summary
    # ------------------------------------------------------------------ #

    def _end_game(self) -> None:
        """Print final statistics and save the log."""
        print("\n" + "=" * 55)
        print(f"{'  GAME OVER':^55}")
        print("=" * 55)

        if self._winner:
            print(f"\n  Winner        : {self._winner.name}")
        print(f"  Total turns   : {self._turn_count}")

        # Final positions – sorted using sorted() + lambda
        print("\n  Final positions:")
        for p in sorted(self._players, key=lambda x: x.position, reverse=True):
            print(f"    {p.name:<12} - {p.position:>3}  ({p.total_moves} moves)")

        # Dice stats
        avg = self._dice.average_roll()
        dist = self._dice.roll_distribution()
        print(f"\n  Dice avg roll : {avg}")
        # Use reduce to find the most frequent face
        if dist:
            most_common = reduce(
                lambda a, b: a if a[1] >= b[1] else b,
                dist.items(),
            )
            print(f"  Most rolled   : {most_common[0]} ({most_common[1]} times)")

        # Last 10 log lines
        print("\n  Game log (last 10 turns):")
        for line in self._log[-10:]:
            print(f"    {line}")

        self._save_log()

    # ------------------------------------------------------------------ #
    #  File I/O – game log
    # ------------------------------------------------------------------ #

    def _save_log(self) -> None:
        """
        Persist the full game log to game_log.txt.

        Demonstrates try / except / else / finally.
        """
        log_path = "game_log.txt"
        fh = None
        try:
            fh = open(log_path, "w", encoding="utf-8")
            fh.write("SNAKE AND LADDER – GAME LOG\n")
            fh.write("=" * 40 + "\n")
            fh.write(f"Winner     : {self._winner.name if self._winner else 'None'}\n")
            fh.write(f"Total turns: {self._turn_count}\n\n")
            fh.write("Turn-by-turn:\n")
            for line in self._log:
                fh.write(f"  {line}\n")
        except OSError as exc:
            print(f"\n  Warning: could not save log – {exc}")
        else:
            print(f"\n  Game log saved -> {os.path.abspath(log_path)}")
        finally:
            if fh:
                fh.close()

    # ------------------------------------------------------------------ #
    #  Properties
    # ------------------------------------------------------------------ #

    @property
    def winner(self) -> Player | None:
        return self._winner

    @property
    def is_over(self) -> bool:
        return self._winner is not None

    @property
    def turn_count(self) -> int:
        return self._turn_count

    # ------------------------------------------------------------------ #
    #  Dunder helpers
    # ------------------------------------------------------------------ #

    def __repr__(self) -> str:
        return (
            f"Game(players={len(self._players)}, "
            f"turns={self._turn_count}, "
            f"winner={self._winner!r})"
        )
