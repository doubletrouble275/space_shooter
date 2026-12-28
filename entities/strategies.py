import math
from abc import ABC, abstractmethod

from .base import Team
from .bullet import Bullet

PLAYER_BULLET_SPEED = 620
ENEMY_BULLET_SPEED = 260


def _direction(team):
    """Игрок стреляет вверх (y уменьшается), враги вниз."""
    return -1 if team is Team.PLAYER else 1


def _make_bullet(x, y, team, speed, angle=0.0):
    """Пуля под углом angle (в градусах) к основному направлению стрельбы."""
    a = math.radians(angle)
    d = _direction(team)
    return Bullet(x, y + d * 14, math.sin(a) * speed, d * math.cos(a) * speed, team)


# ---------- стратегии стрельбы ----------

class FiringStrategy(ABC):
    @abstractmethod
    def fire(self, x, y, team, target=None):
        """Возвращает список пуль для выстрела из точки (x, y).

        target нужен только тем, кто целится (позиция игрока), остальные его игнорируют.
        """


class SingleShot(FiringStrategy):
    def __init__(self, speed=PLAYER_BULLET_SPEED):
        self.speed = speed

    def fire(self, x, y, team, target=None):
        return [_make_bullet(x, y, team, self.speed)]


class DoubleShot(FiringStrategy):
    def __init__(self, gap=16, speed=PLAYER_BULLET_SPEED):
        self.gap = gap
        self.speed = speed

    def fire(self, x, y, team, target=None):
        half = self.gap / 2
        return [
            _make_bullet(x - half, y, team, self.speed),
            _make_bullet(x + half, y, team, self.speed),
        ]


class SpreadShot(FiringStrategy):
    """Веер из count пуль, между соседними angle градусов."""

    def __init__(self, count=3, angle=10, speed=PLAYER_BULLET_SPEED):
        self.count = count
        self.angle = angle
        self.speed = speed

    def fire(self, x, y, team, target=None):
        middle = (self.count - 1) / 2
        return [
            _make_bullet(x, y, team, self.speed, (i - middle) * self.angle)
            for i in range(self.count)
        ]


class AimedShot(FiringStrategy):
    """Одна пуля прямо в игрока. Если цели нет, летит вперёд."""

    def __init__(self, speed=ENEMY_BULLET_SPEED):
        self.speed = speed

    def fire(self, x, y, team, target=None):
        if target is None:
            return [_make_bullet(x, y, team, self.speed)]
        dx = target.x - x
        dy = target.y - y
        dist = math.hypot(dx, dy)
        if dist < 1:
            return [_make_bullet(x, y, team, self.speed)]
        ux, uy = dx / dist, dy / dist
        return [Bullet(x + ux * 14, y + uy * 14, ux * self.speed, uy * self.speed, team)]


# ---------- стратегии движения врагов ----------

class MovementStrategy(ABC):
    @abstractmethod
    def velocity(self, enemy, world):
        """Возвращает скорость (vx, vy) врага на этом шаге."""


class StraightDown(MovementStrategy):
    """Просто летит вниз."""

    def velocity(self, enemy, world):
        return 0.0, enemy.speed


class SineWave(MovementStrategy):
    """Летит вниз и покачивается: боковая скорость меняется по синусоиде."""

    def __init__(self, amplitude=90, frequency=2.0, phase=0.0):
        self.amplitude = amplitude
        self.frequency = frequency
        self.phase = phase

    def velocity(self, enemy, world):
        vx = self.amplitude * math.sin(enemy.age * self.frequency + self.phase)
        return vx, enemy.speed


class ZigZag(MovementStrategy):
    """Летит вниз зигзагом: каждые period секунд боковое направление меняется."""

    def __init__(self, period=1.0, sideways=1.5):
        self.period = period
        self.sideways = sideways
        self._sign = None  # в какую сторону идём первым отрезком

    def velocity(self, enemy, world):
        if self._sign is None:
            # первый отрезок ведёт к центру экрана
            self._sign = 1 if enemy.position.x < world.width / 2 else -1
        leg = int(enemy.age / self.period)
        sign = self._sign if leg % 2 == 0 else -self._sign
        return sign * enemy.speed * self.sideways, enemy.speed


class ChasePlayer(MovementStrategy):
    """Летит прямо на игрока. Если пролетел мимо или игрока нет, просто падает вниз."""

    def velocity(self, enemy, world):
        target = world.player_position()
        if target is None:
            return 0.0, enemy.speed
        dx = target.x - enemy.position.x
        dy = target.y - enemy.position.y
        if dy < 20:
            return 0.0, enemy.speed
        dist = math.hypot(dx, dy)
        return dx / dist * enemy.speed, dy / dist * enemy.speed
