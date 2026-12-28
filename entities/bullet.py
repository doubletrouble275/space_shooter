from .base import GameObject, Team
from .components import Velocity, integrate


class Bullet(GameObject):
    def __init__(self, x, y, vx, vy, team, damage=1):
        super().__init__(x, y, radius=4)
        self.velocity = Velocity(vx, vy)
        self.team = team
        self.damage = damage
        self.sprite_key = "bullet_player" if team is Team.PLAYER else "bullet_enemy"

    def update(self, dt, world):
        integrate(self.position, self.velocity, dt)
        if not world.in_bounds(self.position.x, self.position.y, margin=30):
            self.kill()
