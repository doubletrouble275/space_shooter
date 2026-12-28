from dataclasses import dataclass
from typing import Optional


@dataclass
class Position:
    x: float = 0.0
    y: float = 0.0


@dataclass
class Velocity:
    vx: float = 0.0
    vy: float = 0.0


@dataclass
class Collider:
    radius: float = 8.0


@dataclass
class Health:
    max_hp: int
    hp: Optional[int] = None

    def __post_init__(self):
        if self.hp is None:
            self.hp = self.max_hp

    @property
    def is_dead(self):
        return self.hp <= 0

    def damage(self, amount):
        self.hp = max(0, self.hp - amount)

    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)


def integrate(position, velocity, dt):
    """Сдвигает позицию на скорость * dt. Компоненты друг о друге не знают, их связывает эта функция."""
    position.x += velocity.vx * dt
    position.y += velocity.vy * dt
