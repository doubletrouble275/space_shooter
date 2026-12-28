"""Backward-compatible import path for presentation effects."""
from presentation.effects import (
    DEFAULT_COLOR, DEATH_COLOR, EXPLOSION_COLORS, HIT_COLOR,
    Particle, ParticleSystem, Star, Starfield,
)

__all__ = ["DEFAULT_COLOR", "DEATH_COLOR", "EXPLOSION_COLORS", "HIT_COLOR",
           "Particle", "ParticleSystem", "Star", "Starfield"]
