from .base import GameObject
from .components import Velocity, integrate

# что делает бонус с игроком
EFFECTS = {
    "repair": lambda player: player.heal(1),
    "weapon": lambda player: player.upgrade_weapon(),
}

KINDS = tuple(EFFECTS)


class PowerUp(GameObject):
    def __init__(self, x, y, kind):
        if kind not in EFFECTS:
            raise ValueError(f"неизвестный бонус: {kind}")
        super().__init__(x, y, radius=11)
        self.kind = kind
        self.sprite_key = f"powerup_{kind}"
        self.velocity = Velocity(0, 90)

    def update(self, dt, world):
        integrate(self.position, self.velocity, dt)
        if self.position.y > world.height + 20:
            self.kill()

    def apply(self, player):
        EFFECTS[self.kind](player)
