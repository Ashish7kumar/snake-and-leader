import random
from functools import reduce


class Dice:
    """Represents a configurable N-faced dice."""

    def __init__(self, faces: int = 6):
        if not isinstance(faces, int) or faces < 2:
            raise ValueError(f"Dice must have at least 2 faces, got {faces!r}")
        self._faces = faces
        self._roll_history: list[int] = []

    #core roll methods

    def roll(self) -> int:
        """Roll the dice, record result, and return the value."""
        value = random.randint(1, self._faces)
        self._roll_history.append(value)
        return value

    def roll_generator(self):
        """Generator that yields infinite dice rolls – caller decides when to stop."""
        while True:
            yield self.roll()

    #statistics

    def average_roll(self) -> float:
        """Return the mean of all recorded rolls using reduce."""
        if not self._roll_history:
            return 0.0
        total = reduce(lambda a, b: a + b, self._roll_history)
        return round(total / len(self._roll_history), 2)

    def roll_distribution(self) -> dict[int, int]:
        """Return a frequency map of every roll value using map/filter."""
        return {
            face: len(list(filter(lambda r, f=face: r == f, self._roll_history)))
            for face in range(1, self._faces + 1)
        }

    #properties

    @property
    def faces(self) -> int:
        return self._faces

    @property
    def roll_history(self) -> list[int]:
        return list(self._roll_history)

    @property
    def total_rolls(self) -> int:
        return len(self._roll_history)

    #magic methods

    def __repr__(self) -> str:
        return f"Dice(faces={self._faces}, rolls={self.total_rolls})"
    def __str__(self) -> str:
        return f"Dice with {self._faces} faces, rolled {self.total_rolls} times"
