


class Ladder:
    """
    Represents a ladder on the board.

    A ladder's bottom is at a lower cell number than its top.
    Landing on the bottom climbs the player up to the top.
    """

    def __init__(self, bottom: int, top: int):
        if not isinstance(bottom, int) or not isinstance(top, int):
            raise TypeError(
                f"Ladder positions must be integers, got bottom={bottom!r}, top={top!r}"
            )
        if top <= bottom:
            raise ValueError(
                f"Ladder top ({top}) must be greater than bottom ({bottom})"
            )
        if bottom < 1:
            raise ValueError(f"Ladder bottom must be >= 1, got {bottom}")
        self._bottom = bottom
        self._top = top

    # logic of ladder
    def apply(self, position: int) -> int:
        """Return top if player landed on the bottom, otherwise unchanged."""
        return self._top if position == self._bottom else position

    def climbs(self, position: int) -> bool:
        """Return True if the player lands on this ladder's bottom."""
        return position == self._bottom

    #getters

    @property
    def bottom(self) -> int:
        return self._bottom

    @property
    def top(self) -> int:
        return self._top

    @property
    def height(self) -> int:
        """How many squares the ladder lifts a player up."""
        return self._top - self._bottom

    
    def __repr__(self) -> str:
        return f"Ladder(bottom={self._bottom}, top={self._top})"

    def __str__(self) -> str:
        return f"Ladder [{self._bottom} -> {self._top}]"
