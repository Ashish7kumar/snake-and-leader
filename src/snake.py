class Snake:
    """
    Represents a snake on the board.

    A snake's head is at a higher cell number than its tail.
    Landing on the head slides the player down to the tail.
    """

    def __init__(self, head: int, tail: int):
        if not isinstance(head, int) or not isinstance(tail, int):
            raise TypeError(f"Snake positions must be integers, got head={head!r}, tail={tail!r}")
        if head <= tail:
            raise ValueError(
                f"Snake head ({head}) must be greater than tail ({tail})"
            )
        if tail < 1:
            raise ValueError(f"Snake tail must be >= 1, got {tail}")
        self._head = head
        self._tail = tail

    #snake logic

    def apply(self, position: int) -> int:
        """Return tail if player landed on the head, otherwise unchanged."""
        return self._tail if position == self._head else position

    def bites(self, position: int) -> bool:
        """Return True if the player lands on this snake's head."""
        return position == self._head

    # getters

    @property
    def head(self) -> int:
        return self._head

    @property
    def tail(self) -> int:
        return self._tail

    @property
    def length(self) -> int:
        """How many squares the snake slides a player down."""
        return self._head - self._tail

    #magic methods

    def __repr__(self) -> str:
        return f"Snake(head={self._head}, tail={self._tail})"

    def __str__(self) -> str:
        return f"Snake [{self._head} -> {self._tail}]"
