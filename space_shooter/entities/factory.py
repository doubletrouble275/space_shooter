import math
import random

from .enemy import Enemy, EnemySpec
from .strategies import (
    ENEMY_BULLET_SPEED,
    AimedShot,
    ChasePlayer,
    SineWave,
    SingleShot,
    SpreadShot,
    StraightDown,
    ZigZag,
)
from .weapon import Weapon


def default_specs(rng):
    def armed(strategy, cooldown):
        # у каждого врага своё оружие, а первый выстрел со случайной задержкой,
        # чтобы вся волна не палила одновременно
        return lambda: Weapon(strategy(), cooldown, rng.uniform(0.5, cooldown))

    return [
        EnemySpec("scout", hp=1, speed=150, radius=12, score=10, movement=StraightDown),
        EnemySpec(
            "wasp", hp=2, speed=110, radius=13, score=20,
            movement=lambda: SineWave(90, 2.0, rng.uniform(0, math.tau)),
            weapon=armed(lambda: SingleShot(ENEMY_BULLET_SPEED), 2.4),
        ),
        EnemySpec("kamikaze", hp=2, speed=190, radius=12, score=25, movement=ChasePlayer),
        EnemySpec(
            "gunner", hp=3, speed=70, radius=16, score=35,
            movement=lambda: ZigZag(1.1),
            weapon=armed(lambda: AimedShot(ENEMY_BULLET_SPEED), 1.8),
        ),
        EnemySpec(
            "tank", hp=8, speed=50, radius=24, score=80,
            movement=StraightDown,
            weapon=armed(lambda: SpreadShot(3, 18, ENEMY_BULLET_SPEED), 2.6),
        ),
    ]


class EnemyFactory:
    """Фабрика врагов: по названию типа собирает Enemy со своим движением и оружием.

    Новый тип врага добавляется через register(EnemySpec(...)), код фабрики менять не нужно.
    """

    def __init__(self, rng=None, specs=None):
        self.rng = rng or random.Random()
        self._specs = {}
        for spec in default_specs(self.rng) if specs is None else specs:
            self.register(spec)

    def register(self, spec):
        self._specs[spec.kind] = spec

    def kinds(self):
        return tuple(self._specs)

    def create(self, kind, x, y):
        spec = self._specs.get(kind)
        if spec is None:
            raise ValueError(f"неизвестный тип врага: {kind}")
        movement = spec.movement()
        weapon = spec.weapon() if spec.weapon is not None else None
        return Enemy(x, y, spec, movement, weapon)
