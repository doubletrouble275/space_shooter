from entities.base import Team
from domain.ecs import ComponentStore
from domain.physics import Physics
from entities.bullet import Bullet
from entities.enemy import Enemy
from entities.player import Player
from entities.powerup import PowerUp

from domain.events import EnemyKilled, PlayerDied, PlayerHit, PowerUpCollected, ShotFired

RAM_DAMAGE = 3  # сколько урона получает враг, врезавшийся в игрока


class World:
    """Игровой мир: хранит объекты, двигает их и разбирает столкновения.

    О рисовании мир ничего не знает, а о происходящем сообщает через шину событий.
    """

    def __init__(self, bus, width=None, height=None):
        self.bus = bus
        self.physics = Physics()
        self.ecs = ComponentStore()
        self.width = 800 if width is None else width
        self.height = 640 if height is None else height
        if self.width <= 0 or self.height <= 0:
            raise ValueError("размеры игрового мира должны быть положительными")
        self.player = None
        self.enemies = []
        self.player_bullets = []
        self.enemy_bullets = []
        self.powerups = []
        self.time = 0.0

    # ----- объекты -----

    def spawn(self, obj):
        if isinstance(obj, Player):
            self.player = obj
        elif isinstance(obj, Enemy):
            self.enemies.append(obj)
        elif isinstance(obj, Bullet):
            bullets = self.player_bullets if obj.team is Team.PLAYER else self.enemy_bullets
            bullets.append(obj)
        elif isinstance(obj, PowerUp):
            self.powerups.append(obj)
        else:
            raise TypeError(f"не знаю, куда положить {type(obj).__name__}")
        self.ecs.attach(obj)

    def add_bullets(self, bullets, team):
        for bullet in bullets:
            self.spawn(bullet)
        self.bus.publish(ShotFired(team))

    def player_position(self):
        if self.player is not None and self.player.alive:
            return self.player.position
        return None

    def in_bounds(self, x, y, margin=0):
        return -margin <= x <= self.width + margin and -margin <= y <= self.height + margin

    def drawables(self):
        """Живые объекты в порядке отрисовки (снизу вверх)."""
        for group in (self.powerups, self.enemy_bullets, self.enemies, self.player_bullets):
            for obj in group:
                if obj.alive:
                    yield obj
        if self.player is not None and self.player.alive:
            yield self.player

    # ----- шаг симуляции -----

    def update(self, dt):
        self.time += dt
        for obj in list(self.drawables()):
            obj.update(dt, self)
        self._resolve_collisions()
        self._remove_dead()

    def _resolve_collisions(self):
        for bullet in list(self.player_bullets):
            for enemy in list(self.enemies):
                if bullet.alive and enemy.alive and self.physics.circles_overlap(bullet, enemy):
                    bullet.kill()
                    self._damage_enemy(enemy, bullet.damage)
                    break

        player = self.player
        if player is None or not player.alive:
            return

        for bullet in list(self.enemy_bullets):
            if bullet.alive and player.alive and self.physics.circles_overlap(bullet, player):
                bullet.kill()
                self._damage_player(bullet.damage)

        for enemy in list(self.enemies):
            if enemy.alive and player.alive and self.physics.circles_overlap(enemy, player):
                # таран: игрок получает урон (если не неуязвим), враг тоже страдает
                if self._damage_player(1):
                    self._damage_enemy(enemy, RAM_DAMAGE)

        for powerup in list(self.powerups):
            if powerup.alive and player.alive and self.physics.circles_overlap(powerup, player):
                powerup.apply(player)
                powerup.kill()
                self.bus.publish(PowerUpCollected(powerup.kind))

    def _damage_enemy(self, enemy, amount):
        enemy.take_damage(amount)
        if not enemy.alive:
            self.bus.publish(
                EnemyKilled(enemy.kind, enemy.score_value, enemy.position.x, enemy.position.y)
            )

    def _damage_player(self, amount):
        """Возвращает True, если урон прошёл (не сработала неуязвимость)."""
        player = self.player
        if not player.take_damage(amount):
            return False
        x, y = player.position.x, player.position.y
        self.bus.publish(PlayerHit(player.health.hp, x, y))
        if not player.alive:
            self.bus.publish(PlayerDied(x, y))
        return True

    def _remove_dead(self):
        for attribute in ("enemies", "player_bullets", "enemy_bullets", "powerups"):
            group = getattr(self, attribute)
            alive = []
            for obj in group:
                if obj.alive:
                    alive.append(obj)
                else:
                    self.ecs.detach(obj)
            setattr(self, attribute, alive)
        if self.player is not None and not self.player.alive:
            self.ecs.detach(self.player)
