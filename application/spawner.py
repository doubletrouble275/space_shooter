import random

from domain.events import WaveStarted

# тип врага, с какой волны появляется, вес при случайном выборе
UNLOCKS = (
    ("scout", 1, 6),
    ("wasp", 2, 4),
    ("kamikaze", 3, 3),
    ("gunner", 4, 3),
    ("tank", 5, 1),
)


class WaveSpawner:
    """Запускает волны врагов: с каждой волной врагов больше, а интервал меньше."""

    def __init__(self, factory, bus, rng=None, wave_pause=2.5):
        self.factory = factory
        self.bus = bus
        self.rng = rng or random.Random()
        self.wave_pause = wave_pause
        self.wave = 0
        self.left = 0  # сколько врагов текущей волны ещё не вышло
        self.interval = 1.0
        self.timer = 0.0
        self.pause_timer = 1.0  # первая волна начнётся через секунду

    def available_kinds(self):
        return [(kind, weight) for kind, first, weight in UNLOCKS if first <= self.wave]

    def update(self, dt, world):
        if self.left > 0:
            self.timer -= dt
            if self.timer <= 0:
                self._spawn_one(world)
                self.left -= 1
                self.timer = self.interval
            return

        if world.enemies:
            return  # ждём, пока игрок разберётся с текущей волной

        self.pause_timer -= dt
        if self.pause_timer <= 0:
            self._start_wave()

    def _start_wave(self):
        self.wave += 1
        self.left = 5 + self.wave * 2
        self.interval = max(0.3, 1.1 - self.wave * 0.06)
        self.timer = 0.0
        self.pause_timer = self.wave_pause
        self.bus.publish(WaveStarted(self.wave))

    def _spawn_one(self, world):
        kinds, weights = zip(*self.available_kinds())
        kind = self.rng.choices(kinds, weights)[0]
        x = self.rng.uniform(30, world.width - 30)
        world.spawn(self.factory.create(kind, x, -30))
