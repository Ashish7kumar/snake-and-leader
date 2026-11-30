
import json
from functools import wraps

import numpy as np
import pandas as pd

from src.snake import Snake
from src.ladder import Ladder




def log_event(func):
    """Decorator that silently passes through; hook for future logging."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper


# ------------------------------------------------------------------ #
#  Board class
# ------------------------------------------------------------------ #

class Board:
    """
    Represents the game board.

    Responsibilities
    ----------------
    * Hold the board size and the lists of snakes / ladders.
    * Compute a player's new position after landing (snake/ladder check).
    * Render a visual grid to the terminal.
    * Expose a pandas DataFrame summary of the board configuration.
    * Support loading from a JSON config file (class method).

    Implementation notes
    --------------------
    * Internal cell array uses numpy for efficient indexing.
    * Board cells are 1-indexed; index 0 is unused.
    """

    COLS = 10  # fixed column count for all board sizes

    def __init__(self, size: int = 100):
        if not isinstance(size, int) or size < 10:
            raise ValueError(f"Board size must be an integer >= 10, got {size!r}")
        if size % self.COLS != 0:
            raise ValueError(
                f"Board size must be a multiple of {self.COLS}, got {size}"
            )
        self._size = size
        self._snakes: list[Snake] = []
        self._ladders: list[Ladder] = []
        # numpy array: index = cell number; value = redirect target (0 = none)
        self._redirect = np.zeros(size + 1, dtype=int)

    # ------------------------------------------------------------------ #
    #  Factory: load from JSON
    # ------------------------------------------------------------------ #

    @classmethod
    def from_config(cls, config_path: str) -> "Board":
        """
        Create a Board instance from a JSON configuration file.

        Expected JSON shape::

            {
                "board_size": 100,
                "snakes":  [{"head": 97, "tail": 78}, ...],
                "ladders": [{"bottom": 4, "top": 14}, ...]
            }

        Raises
        ------
        FileNotFoundError
            If the path does not exist.
        ValueError
            If the JSON is malformed or contains invalid configuration.
        """
        try:
            with open(config_path, "r", encoding="utf-8") as fh:
                raw = fh.read()
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Configuration file not found: {config_path!r}"
            )
        except OSError as exc:
            raise OSError(f"Cannot read config file: {exc}") from exc
        finally:
            pass  # always executed – 'finally' demo

        try:
            config = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Corrupt / invalid JSON in {config_path!r}: {exc}") from exc

        try:
            board = cls(size=int(config.get("board_size", 100)))

            for s in config.get("snakes", []):
                board.add_snake(Snake(int(s["head"]), int(s["tail"])))

            for lad in config.get("ladders", []):
                board.add_ladder(Ladder(int(lad["bottom"]), int(lad["top"])))

        except KeyError as exc:
            raise ValueError(f"Missing required field in config: {exc}") from exc
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid value in config: {exc}") from exc

        return board

    # ------------------------------------------------------------------ #
    #  Mutators
    # ------------------------------------------------------------------ #

    def add_snake(self, snake: Snake) -> None:
        """Add a snake after validating its positions are on the board."""
        if snake.head > self._size:
            raise ValueError(
                f"Snake head {snake.head} exceeds board size {self._size}"
            )
        if snake.tail < 1:
            raise ValueError(f"Snake tail {snake.tail} must be >= 1")
        self._snakes.append(snake)
        self._redirect[snake.head] = snake.tail  # numpy write

    def add_ladder(self, ladder: Ladder) -> None:
        """Add a ladder after validating its positions are on the board."""
        if ladder.top > self._size:
            raise ValueError(
                f"Ladder top {ladder.top} exceeds board size {self._size}"
            )
        if ladder.bottom < 1:
            raise ValueError(f"Ladder bottom {ladder.bottom} must be >= 1")
        self._ladders.append(ladder)
        self._redirect[ladder.bottom] = ladder.top  # numpy write

    # ------------------------------------------------------------------ #
    #  Core query
    # ------------------------------------------------------------------ #

    @log_event
    def get_new_position(self, position: int) -> tuple[int, str | None]:
        """
        Return *(final_position, event_message)* for the given position.

        Uses the numpy redirect array for O(1) lookup.
        """
        target = int(self._redirect[position])  # numpy int → Python int
        if target != 0:
            # Determine whether it's a snake or ladder
            if target < position:
                msg = f"SNAKE! Slid from {position} to {target}"
            else:
                msg = f"LADDER! Climbed from {position} to {target}"
            return target, msg
        return position, None

    # ------------------------------------------------------------------ #
    #  Queries using map / filter
    # ------------------------------------------------------------------ #

    def snake_heads(self) -> list[int]:
        """All snake head positions – list comprehension with map."""
        return list(map(lambda s: s.head, self._snakes))

    def ladder_bottoms(self) -> list[int]:
        """All ladder bottom positions – list comprehension with filter."""
        return list(map(lambda lad: lad.bottom, self._ladders))

    def dangerous_cells(self) -> list[int]:
        """Cells that send a player backward (snake heads)."""
        return list(filter(lambda c: c > 0, self.snake_heads()))

    def helpful_cells(self) -> list[int]:
        """Cells that send a player forward (ladder bottoms)."""
        return list(filter(lambda c: c > 0, self.ladder_bottoms()))

    # ------------------------------------------------------------------ #
    #  Pandas summary
    # ------------------------------------------------------------------ #

    def summary_dataframe(self) -> pd.DataFrame:
        """
        Return a pandas DataFrame with all snakes and ladders sorted by
        their starting position.
        """
        rows = []
        for s in self._snakes:
            rows.append({"type": "Snake",  "from": s.head,   "to": s.tail,  "change": s.tail  - s.head})
        for lad in self._ladders:
            rows.append({"type": "Ladder", "from": lad.bottom, "to": lad.top, "change": lad.top - lad.bottom})

        if not rows:
            return pd.DataFrame(columns=["type", "from", "to", "change"])

        df = pd.DataFrame(rows)
        return df.sort_values("from").reset_index(drop=True)

    # ------------------------------------------------------------------ #
    #  Terminal display
    # ------------------------------------------------------------------ #

    def display(self, player_positions: dict[str, int] | None = None) -> None:
        """
        Print a coloured grid of the board.

        Parameters
        ----------
        player_positions : dict mapping token → position
        """
        if player_positions is None:
            player_positions = {}

        # Build reverse map: position → list[token]
        pos_map: dict[int, list[str]] = {}
        for token, pos in player_positions.items():
            pos_map.setdefault(pos, []).append(token)

        snake_set  = set(self.snake_heads())
        ladder_set = set(self.ladder_bottoms())

        total_rows = self._size // self.COLS
        cell_w = 6  # characters per cell

        border = "+" + ("-" * cell_w + "+") * self.COLS

        print()
        print(border)
        for row in range(total_rows - 1, -1, -1):
            # Even row: left-to-right; odd row: right-to-left (snake pattern)
            if row % 2 == 0:
                cells = list(range(row * self.COLS + 1, (row + 1) * self.COLS + 1))
            else:
                cells = list(range((row + 1) * self.COLS, row * self.COLS, -1))

            line = "|"
            for cell in cells:
                if cell in pos_map:
                    label = ",".join(pos_map[cell])
                elif cell in snake_set:
                    label = "S" + str(cell)
                elif cell in ladder_set:
                    label = "L" + str(cell)
                else:
                    label = str(cell)
                line += f"{label:^{cell_w}}|"
            print(line)
            print(border)

        print("  Legend: S=Snake head  L=Ladder bottom  tokens=Players")
        print()

    # ------------------------------------------------------------------ #
    #  Generator: iterate all cells
    # ------------------------------------------------------------------ #

    def cells_gen(self):
        """Generator that yields every cell number from 1 to board_size."""
        yield from range(1, self._size + 1)

    # ------------------------------------------------------------------ #
    #  Properties
    # ------------------------------------------------------------------ #

    @property
    def size(self) -> int:
        return self._size

    @property
    def snakes(self) -> list[Snake]:
        return list(self._snakes)

    @property
    def ladders(self) -> list[Ladder]:
        return list(self._ladders)

    # ------------------------------------------------------------------ #
    #  Dunder helpers
    # ------------------------------------------------------------------ #

    def __repr__(self) -> str:
        return (
            f"Board(size={self._size}, "
            f"snakes={len(self._snakes)}, "
            f"ladders={len(self._ladders)})"
        )
