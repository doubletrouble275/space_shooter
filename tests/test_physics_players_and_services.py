import random

from core.config import Config
from core.event_bus import EventBus
from logic.events import EnemyKilled, WaveStarted
from logic.physics import Physics
from entities.base import Team
from entities.bullet import Bullet
from entities.factory import EnemyFactory
from entities.player import Player
from entities.powerup import PowerUp
from logic.drops import DropSystem
from logic.spawner import WaveSpawner
from logic.world import World


def test_physics_circle_overlap_includes_touching_edges():
    first = Bullet(0, 0, 0, 0, Team.PLAYER)
    second = Bullet(8, 0, 0, 0, Team.ENEMY)
    assert Physics.circles_overlap(first, second)
    second.position.x = 8.01
    assert not Physics.circles_overlap(first, second)


def test_player_normalizes_diagonal_movement_and_stays_in_bounds():
    world = World(EventBus(), width=200, height=240)
    player = Player(100, 160)
    world.spawn(player)
    player.steer(1, 1)
    world.update(0.1)
    dx = player.position.x - 100
    dy = player.position.y - 160
    assert round((dx * dx + dy * dy) ** 0.5, 5) == 32.0
    player.position.x = -100
    player.position.y = -100
    player.update(0.01, world)
    assert player.position.x >= player.radius
    assert player.position.y >= world.height * 0.3


def test_player_damage_uses_invulnerability_and_weapon_level_changes():
    player = Player(100, 200)
    assert player.take_damage(1)
    assert not player.take_damage(1)
    assert player.health.hp == player.health.max_hp - 1
    assert player.weapon_level == 0
    player.upgrade_weapon()
    assert player.weapon_level == 1


def test_drop_system_spawns_a_powerup_after_enemy_kill():
    bus = EventBus()
    world = World(bus, width=200, height=300)
    drops = DropSystem(world, rng=random.Random(3), chance=1.0)
    drops.connect(bus)
    bus.publish(EnemyKilled("scout", 10, 70, 90))
    assert len(world.powerups) == 1
    assert isinstance(world.powerups[0], PowerUp)
    assert world.powerups[0].position.x == 70
    drops.disconnect(bus)


def test_wave_spawner_announces_wave_and_increases_enemy_count():
    bus = EventBus()
    started = []
    bus.subscribe(WaveStarted, started.append)
    spawner = WaveSpawner(EnemyFactory(random.Random(4)), bus, random.Random(4))
    spawner._start_wave()
    assert spawner.wave == 1
    assert spawner.left == 7
    assert spawner.available_kinds() == [("scout", 6)]
    assert started == [WaveStarted(1)]
    spawner._start_wave()
    assert spawner.left == 9
    assert {kind for kind, _weight in spawner.available_kinds()} == {"scout", "wasp"}


def test_config_is_singleton_and_resettable():
    Config.reset()
    first = Config()
    second = Config()
    assert first is second
    first.width = 123
    assert Config().width == 123
    Config.reset()
    assert Config().width == 800


def test_enemy_ai_fsm_switches_between_approach_and_attack():
    from entities.ai_states import AttackState, ApproachState

    world = World(EventBus(), width=300, height=400)
    world.spawn(Player(150, 320))
    enemy = EnemyFactory(random.Random(7)).create("wasp", 120, 100)
    assert isinstance(enemy.ai_state, ApproachState)
    enemy.update(0.01, world)
    assert isinstance(enemy.ai_state, AttackState)
    assert enemy.ai_state.can_attack
    enemy.position.y = world.height * 0.90
    enemy.update(0.01, world)
    assert isinstance(enemy.ai_state, ApproachState)
    assert not enemy.ai_state.can_attack


def test_player_settings_are_injected_without_global_config_dependency():
    player = Player(10, 20, hp=8, speed=210, cooldown=0.1, invulnerable_time=2.0)
    assert player.health.max_hp == 8
    assert player.speed == 210
    assert player.weapon.cooldown == 0.1
    assert player._invulnerable_time == 2.0


def test_world_and_drop_configuration_validate_boundaries():
    import pytest

    with pytest.raises(ValueError):
        World(EventBus(), width=0, height=100)
    with pytest.raises(ValueError):
        DropSystem(World(EventBus()), chance=1.5)

def test_player_hitbox_matches_visible_ship_scale():
    player = Player(100, 100)
    # The custom player sprite is 74x77; a 13px radius was much too small.
    assert player.radius == 25

