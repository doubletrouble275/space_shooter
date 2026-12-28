from entities.base import Team

from logic.events import EnemyKilled, PlayerHit, PowerUpCollected, ShotFired, WaveStarted

SOUND_FOR_EVENT = {
    ShotFired: "shot",
    EnemyKilled: "boom",
    PlayerHit: "hit",
    PowerUpCollected: "power",
    WaveStarted: "wave",
}


class SoundEffects:
    """Подписывается на события и просит AudioManager сыграть нужный звук."""

    def __init__(self, audio):
        self.audio = audio

    def connect(self, bus):
        for event_type in SOUND_FOR_EVENT:
            bus.subscribe(event_type, self._on_event)

    def disconnect(self, bus):
        for event_type in SOUND_FOR_EVENT:
            bus.unsubscribe(event_type, self._on_event)

    def _on_event(self, event):
        # выстрелы врагов не озвучиваем, иначе будет сплошная трескотня
        if isinstance(event, ShotFired) and event.team is not Team.PLAYER:
            return
        self.audio.play(SOUND_FOR_EVENT[type(event)])
