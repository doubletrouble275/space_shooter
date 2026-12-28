"""Backward-compatible import path for domain events."""
from domain.events import (  # noqa: F401
    EnemyKilled,
    PlayerDied,
    PlayerHit,
    PowerUpCollected,
    ShotFired,
    WaveStarted,
)

__all__ = [
    "ShotFired", "EnemyKilled", "PlayerHit", "PlayerDied",
    "PowerUpCollected", "WaveStarted",
]
