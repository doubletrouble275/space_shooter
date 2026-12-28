"""Input commands and a bounded undo history (Command pattern)."""
from abc import ABC, abstractmethod
from dataclasses import dataclass


class Command(ABC):
    reversible = False

    @abstractmethod
    def execute(self, player, world):
        """Apply this command. Reversible commands return a memento."""

    def undo(self, player, world, memento) -> None:
        raise NotImplementedError(f"{type(self).__name__} cannot be undone")


@dataclass(frozen=True)
class MoveCommand(Command):
    dx: int
    dy: int
    reversible = True

    def execute(self, player, world):
        previous_position = (player.position.x, player.position.y)
        player.steer(self.dx, self.dy)
        return previous_position

    def undo(self, player, world, memento):
        player.position.x, player.position.y = memento
        # Any pending input is discarded so the restored position is stable
        # for at least the current simulation step.
        player._dx = 0.0
        player._dy = 0.0


@dataclass(frozen=True)
class FireCommand(Command):
    def execute(self, player, world):
        return player.try_fire(world)


class CommandHistory:
    """Stores only reversible commands; old entries are discarded at capacity."""

    def __init__(self, limit: int = 120):
        if limit < 1:
            raise ValueError("limit должен быть не меньше 1")
        self.limit = limit
        self._items = []

    def execute(self, command: Command, player, world):
        memento = command.execute(player, world)
        if command.reversible:
            self._items.append((command, memento))
            if len(self._items) > self.limit:
                del self._items[0]
        return memento

    def undo(self, player, world) -> bool:
        if not self._items:
            return False
        command, memento = self._items.pop()
        command.undo(player, world, memento)
        return True

    def clear(self) -> None:
        self._items.clear()

    def __len__(self):
        return len(self._items)
