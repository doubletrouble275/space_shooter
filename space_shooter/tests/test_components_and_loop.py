import pytest

from core.game_loop import FixedStepLoop
from entities.components import Health, Position, Velocity, integrate


def test_integrate_moves_by_velocity_times_dt():
    position = Position(10, 20)
    integrate(position, Velocity(3, -4), 0.5)
    assert (position.x, position.y) == (11.5, 18)


def test_health_clamps_damage_and_healing():
    health = Health(max_hp=5)
    health.damage(8)
    assert health.hp == 0
    assert health.is_dead
    health.heal(2)
    assert health.hp == 2
    health.heal(100)
    assert health.hp == 5


def test_fixed_step_loop_runs_exact_number_of_steps():
    loop = FixedStepLoop(step=0.1, max_frame=0.5)
    steps = []
    assert loop.advance(0.35, steps.append) == 3
    assert steps == [0.1, 0.1, 0.1]
    assert 0 <= loop.alpha < 1


def test_fixed_step_loop_caps_long_frames():
    loop = FixedStepLoop(step=0.02, max_frame=0.1)
    assert loop.advance(1.0, lambda _dt: None) == 5


def test_fixed_step_loop_rejects_invalid_values():
    with pytest.raises(ValueError):
        FixedStepLoop(step=0)
    with pytest.raises(ValueError):
        FixedStepLoop(max_frame=0)
    with pytest.raises(ValueError):
        FixedStepLoop().advance(-0.1, lambda _dt: None)


def test_game_object_logging_mixin_uses_class_logger(caplog):
    from entities.player import Player
    import logging

    player = Player(10, 20)
    with caplog.at_level(logging.DEBUG):
        player.kill()
    assert "destroyed" in caplog.text
