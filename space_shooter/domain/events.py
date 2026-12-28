"""Domain events emitted by the simulation and consumed by application services."""
from dataclasses import dataclass

from entities.base import Team


@dataclass(frozen=True)
class ShotFired:
    team: Team


@dataclass(frozen=True)
class EnemyKilled:
    kind: str
    score: int
    x: float
    y: float


@dataclass(frozen=True)
class PlayerHit:
    hp: int
    x: float
    y: float


@dataclass(frozen=True)
class PlayerDied:
    x: float
    y: float


@dataclass(frozen=True)
class PowerUpCollected:
    kind: str


@dataclass(frozen=True)
class WaveStarted:
    number: int
