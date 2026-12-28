from dataclasses import dataclass
from typing import Callable, Optional

from .ai_states import ApproachState, EnemyAIState
from .base import Team
from .components import integrate
from .ship import Ship
from .strategies import MovementStrategy
from .weapon import Weapon


@dataclass
class EnemySpec:
    """Описание типа врага. По нему фабрика собирает готовые объекты."""

    kind: str
    hp: int
    speed: float
    radius: float
    score: int
    movement: Callable[[], MovementStrategy]
    weapon: Optional[Callable[[], Weapon]] = None


class Enemy(Ship):
    def __init__(self, x, y, spec, movement, weapon=None):
        super().__init__(x, y, spec.hp, spec.radius, Team.ENEMY, weapon)
        self.kind = spec.kind
        self.sprite_key = spec.kind
        self.score_value = spec.score
        self.speed = spec.speed
        self.movement = movement
        self.ai_state: EnemyAIState = ApproachState()
        self.age = 0.0

    def set_ai_state(self, state: EnemyAIState):
        if type(state) is not type(self.ai_state):
            self.log_debug("AI state: %s -> %s", type(self.ai_state).__name__, type(state).__name__)
            self.ai_state = state

    def update(self, dt, world):
        self.age += dt
        self.velocity.vx, self.velocity.vy = self.movement.velocity(self, world)
        integrate(self.position, self.velocity, dt)
        self.position.x = min(max(self.position.x, self.radius), world.width - self.radius)
        self.ai_state.update(self, world)

        if self.weapon is not None:
            self.weapon.tick(dt)
            if self.ai_state.can_attack:
                self.try_fire(world)

        if self.position.y > world.height + 40:
            self.kill()
