
from functools import wraps



def track_move(func):
    """
    Decorator applied to Player.move().
    Records (old_position, new_position) in history whenever the
    player's position actually changes after the call.
    """
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        before = self._position
        result = func(self, *args, **kwargs)
        after = self._position
        if after != before:
            self._move_history.append((before, after))
        return result
    return wrapper

#player class
class Player:
    """
    Represents a single player in the game.

    Responsibilities
    ----------------
    * Hold current board position (starts at 0 / off-board).
    * Move by a dice roll; refuse to go beyond the winning square.
    * Report whether the winning square has been reached.
    * Expose move history as a generator.
    """

    _TOKENS = ["◆", "▲", "●", "■"]  #tokens

    def __init__(self, name: str, token: str | None = None):
        if not name or not name.strip():
            raise ValueError("Player name cannot be empty")
        self._name = name.strip()
        self._token = token or "P"
        self._position: int = 0
        self._move_history: list[tuple[int, int]] = []

    #moves
    @track_move
    def move(self, steps: int, board_size: int) -> bool:
        """
        Advance the player by *steps* cells.

        Returns True if the move was accepted, False if it would
        overshoot the winning square (position unchanged in that case).
        """
        if steps < 1:
            raise ValueError(f"Steps must be a positive integer, got {steps}")
        new_pos = self._position + steps
        if new_pos > board_size:
            return False          
        self._position = new_pos
        return True

    def has_won(self, board_size: int) -> bool:
        """True when the player is exactly on the final cell."""
        return self._position == board_size

    #history generator
    def move_history_gen(self):
        """Generator that yields (from, to) tuples from move history."""
        yield from self._move_history

    #getters and setters
    @property
    def name(self) -> str:
        return self._name

    @property
    def token(self) -> str:
        return self._token

    @property
    def position(self) -> int:
        return self._position

    @position.setter
    def position(self, value: int):
        """Direct position setter – used by Board for snake/ladder teleport."""
        if value < 0:
            raise ValueError(f"Position cannot be negative, got {value}")
        self._position = value

    @property
    def total_moves(self) -> int: 
        return len(self._move_history)

    #magic methods

    def __repr__(self) -> str:
        return f"Player(name={self._name!r}, position={self._position})"

    def __str__(self) -> str:
        return f"{self._name} @ {self._position}"
