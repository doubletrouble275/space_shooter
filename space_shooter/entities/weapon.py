from dataclasses import dataclass

from .strategies import FiringStrategy


@dataclass
class Weapon:
    """Компонент оружия: перезарядка плюс сменная стратегия выстрела."""

    strategy: FiringStrategy
    cooldown: float
    timer: float = 0.0

    @property
    def ready(self):
        return self.timer <= 0

    def tick(self, dt):
        self.timer = max(0.0, self.timer - dt)

    def fire(self, x, y, team, target=None):
        if not self.ready:
            return []
        self.timer = self.cooldown
        return self.strategy.fire(x, y, team, target)
