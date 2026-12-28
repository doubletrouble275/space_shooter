"""Finite-state machine for an enemy's tactical behaviour."""
from abc import ABC, abstractmethod


class EnemyAIState(ABC):
    """Tactical state; movement path is still supplied by MovementStrategy."""

    can_attack = False

    @abstractmethod
    def update(self, enemy, world) -> None:
        ...


class ApproachState(EnemyAIState):
    """Enemy approaches the play area before entering its firing lane."""

    def update(self, enemy, world) -> None:
        player = world.player_position()
        attack_zone = world.height * 0.12 <= enemy.position.y < world.height * 0.85
        if enemy.weapon is not None and player is not None and attack_zone:
            enemy.set_ai_state(AttackState())


class AttackState(EnemyAIState):
    """Enemy may fire while it has a target and remains in the attack zone."""

    can_attack = True

    def update(self, enemy, world) -> None:
        player = world.player_position()
        left_attack_zone = enemy.position.y >= world.height * 0.85
        if player is None or left_attack_zone:
            enemy.set_ai_state(ApproachState())
