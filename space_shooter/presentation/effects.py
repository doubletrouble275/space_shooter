import math
import random
from dataclasses import dataclass

import pygame

from logic.events import EnemyKilled, PlayerDied, PlayerHit

EXPLOSION_COLORS = {
    "scout": (230, 90, 70),
    "wasp": (240, 200, 70),
    "kamikaze": (200, 110, 240),
    "gunner": (90, 210, 130),
    "tank": (210, 200, 190),
}
DEFAULT_COLOR = (255, 160, 60)
HIT_COLOR = (120, 200, 255)
DEATH_COLOR = (255, 200, 100)


@dataclass
class Star:
    x: float
    y: float
    speed: float


class Starfield:
    """Фон из звёзд, ползущих вниз с тремя скоростями (дальние медленнее)."""

    def __init__(self, width, height, count=90, rng=None):
        self.width = width
        self.height = height
        self.rng = rng or random.Random()
        self.stars = [
            Star(self.rng.uniform(0, width), self.rng.uniform(0, height), self.rng.choice((30, 60, 100)))
            for _ in range(count)
        ]

    def update(self, dt):
        for star in self.stars:
            star.y += star.speed * dt
            if star.y > self.height:
                star.y = 0
                star.x = self.rng.uniform(0, self.width)

    def draw(self, surface):
        for star in self.stars:
            shade = 80 + int(star.speed)
            size = 1 if star.speed < 60 else 2
            pygame.draw.rect(surface, (shade, shade, shade), (int(star.x), int(star.y), size, size))


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    color: tuple
    size: float


class ParticleSystem:
    """Искры от взрывов. Сами рождаются по событиям шины."""

    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self.items = []

    def connect(self, bus):
        bus.subscribe(EnemyKilled, self._on_enemy_killed)
        bus.subscribe(PlayerHit, self._on_player_hit)
        bus.subscribe(PlayerDied, self._on_player_died)

    def disconnect(self, bus):
        bus.unsubscribe(EnemyKilled, self._on_enemy_killed)
        bus.unsubscribe(PlayerHit, self._on_player_hit)
        bus.unsubscribe(PlayerDied, self._on_player_died)

    def burst(self, x, y, color, count=16, speed=160):
        for _ in range(count):
            angle = self.rng.uniform(0, math.tau)
            v = self.rng.uniform(speed * 0.3, speed)
            life = self.rng.uniform(0.3, 0.7)
            self.items.append(
                Particle(x, y, math.cos(angle) * v, math.sin(angle) * v, life, life, color, self.rng.uniform(2, 4))
            )

    def update(self, dt):
        for p in self.items:
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.life -= dt
        self.items = [p for p in self.items if p.life > 0]

    def draw(self, surface):
        for p in self.items:
            fade = p.life / p.max_life
            color = tuple(int(c * fade) for c in p.color)
            size = max(1, int(p.size * fade))
            pygame.draw.rect(surface, color, (int(p.x - size / 2), int(p.y - size / 2), size, size))

    def _on_enemy_killed(self, event):
        self.burst(event.x, event.y, EXPLOSION_COLORS.get(event.kind, DEFAULT_COLOR))

    def _on_player_hit(self, event):
        self.burst(event.x, event.y, HIT_COLOR, count=10, speed=120)

    def _on_player_died(self, event):
        self.burst(event.x, event.y, DEATH_COLOR, count=50, speed=260)
