import random

from entities.powerup import KINDS, PowerUp

from domain.events import EnemyKilled


class DropSystem:
    """С некоторым шансом роняет бонус на месте погибшего врага."""

    def __init__(self, world, rng=None, chance=None):
        self.world = world
        self.rng = rng or random.Random()
        self.chance = 0.12 if chance is None else chance
        if not 0.0 <= self.chance <= 1.0:
            raise ValueError("chance должен быть в диапазоне от 0 до 1")

    def connect(self, bus):
        bus.subscribe(EnemyKilled, self._on_kill)

    def disconnect(self, bus):
        bus.unsubscribe(EnemyKilled, self._on_kill)

    def _on_kill(self, event):
        if self.rng.random() < self.chance:
            kind = self.rng.choice(KINDS)
            self.world.spawn(PowerUp(event.x, event.y, kind))
