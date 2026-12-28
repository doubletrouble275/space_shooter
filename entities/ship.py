from .base import GameObject
from .components import Health, Velocity


class Ship(GameObject):
    """Корабль: у него есть здоровье, скорость и (необязательно) оружие."""

    def __init__(self, x, y, hp, radius, team, weapon=None):
        super().__init__(x, y, radius)
        self.team = team
        self.velocity = Velocity()
        self.health = Health(hp)
        self.weapon = weapon

    def take_damage(self, amount):
        """Возвращает True, если урон прошёл."""
        self.health.damage(amount)
        if self.health.is_dead:
            self.kill()
        return True

    def try_fire(self, world):
        if self.weapon is None:
            return False
        bullets = self.weapon.fire(
            self.position.x, self.position.y, self.team, world.player_position()
        )
        if not bullets:
            return False
        world.add_bullets(bullets, self.team)
        return True
