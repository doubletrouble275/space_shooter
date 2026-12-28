from domain.events import EnemyKilled, WaveStarted


class ScoreBoard:
    """Считает очки, убийства и номер волны, слушая события."""

    def __init__(self):
        self.score = 0
        self.kills = 0
        self.wave = 0

    def connect(self, bus):
        bus.subscribe(EnemyKilled, self._on_kill)
        bus.subscribe(WaveStarted, self._on_wave)

    def disconnect(self, bus):
        bus.unsubscribe(EnemyKilled, self._on_kill)
        bus.unsubscribe(WaveStarted, self._on_wave)

    def _on_kill(self, event):
        self.score += event.score
        self.kills += 1

    def _on_wave(self, event):
        self.wave = event.number
