import math

from .base import Team
from .components import integrate
from .ship import Ship
from .strategies import DoubleShot, SingleShot, SpreadShot
from .weapon import Weapon

# Уровни оружия: бонус поднимает уровень, попадание по кораблю опускает.
DEFAULT_PLAYER_HP = 5
DEFAULT_PLAYER_SPEED = 320
DEFAULT_PLAYER_COOLDOWN = 0.2
DEFAULT_INVULNERABLE_TIME = 1.2

WEAPON_LEVELS = (
    lambda: SingleShot(),
    lambda: DoubleShot(),
    lambda: SpreadShot(3, 10),
    lambda: SpreadShot(5, 9),
)


class Player(Ship):
    sprite_key = "player"

    def __init__(
        self,
        x,
        y,
        hp=DEFAULT_PLAYER_HP,
        speed=DEFAULT_PLAYER_SPEED,
        cooldown=DEFAULT_PLAYER_COOLDOWN,
        invulnerable_time=DEFAULT_INVULNERABLE_TIME,
    ):
        weapon = Weapon(WEAPON_LEVELS[0](), cooldown)
        # Hitbox should roughly match the visible ship sprite (player.png is 74x77).
        super().__init__(x, y, hp, 25, Team.PLAYER, weapon)
        self.speed = speed
        self.weapon_level = 0
        self.invulnerable_timer = 0.0
        self._invulnerable_time = invulnerable_time
        # направление, которое накопили команды управления за этот шаг
        self._dx = 0.0
        self._dy = 0.0

    @property
    def invulnerable(self):
        return self.invulnerable_timer > 0

    def steer(self, dx, dy):
        self._dx += dx
        self._dy += dy

    def update(self, dt, world):
        self.weapon.tick(dt)
        self.invulnerable_timer = max(0.0, self.invulnerable_timer - dt)

        length = math.hypot(self._dx, self._dy)
        if length > 0:
            self.velocity.vx = self._dx / length * self.speed
            self.velocity.vy = self._dy / length * self.speed
        else:
            self.velocity.vx = self.velocity.vy = 0.0
        self._dx = self._dy = 0.0

        integrate(self.position, self.velocity, dt)
        self._keep_inside(world)

    def _keep_inside(self, world):
        r = self.radius
        self.position.x = min(max(self.position.x, r), world.width - r)
        self.position.y = min(max(self.position.y, world.height * 0.3), world.height - r)

    def take_damage(self, amount):
        if self.invulnerable:
            return False
        super().take_damage(amount)
        self.invulnerable_timer = self._invulnerable_time
        self._set_weapon_level(self.weapon_level - 1)
        return True

    def heal(self, amount):
        self.health.heal(amount)

    def upgrade_weapon(self):
        self._set_weapon_level(self.weapon_level + 1)

    def _set_weapon_level(self, level):
        self.weapon_level = max(0, min(level, len(WEAPON_LEVELS) - 1))
        self.weapon.strategy = WEAPON_LEVELS[self.weapon_level]()
