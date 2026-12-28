from abc import ABC, abstractmethod
from enum import Enum
from typing import Protocol

from .components import Collider, Position, Velocity
from .logging import LoggingMixin
from logic.physics import Physics


class Team(Enum):
    PLAYER = "player"
    ENEMY = "enemy"


class Drawable(Protocol):
    """Что нужно рендереру: где объект и каким спрайтом его рисовать."""

    position: Position
    sprite_key: str


class Movable(Protocol):
    """Protocol for objects updated through position and velocity."""

    position: Position
    velocity: Velocity


class Collidable(Protocol):
    """Что нужно для проверки столкновений: позиция и радиус."""

    position: Position

    @property
    def radius(self) -> float:
        ...


class GameObject(LoggingMixin, ABC):
    """Общий предок всех объектов мира."""

    sprite_key = ""

    def __init__(self, x, y, radius=0.0):
        self.position = Position(x, y)
        self.collider = Collider(radius)
        self.alive = True

    @property
    def radius(self):
        return self.collider.radius

    def kill(self):
        if self.alive:
            self.log_debug("%s destroyed at (%.1f, %.1f)", type(self).__name__,
                           self.position.x, self.position.y)
        self.alive = False

    @abstractmethod
    def update(self, dt, world):
        ...


def overlaps(a: Collidable, b: Collidable) -> bool:
    """Совместимый helper; геометрия вынесена в logic.physics.Physics."""
    return Physics.circles_overlap(a, b)
