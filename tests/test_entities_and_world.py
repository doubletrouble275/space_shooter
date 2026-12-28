import random

import pytest

from core.event_bus import EventBus
from logic.events import EnemyKilled, PlayerHit
from entities.base import Team
from entities.bullet import Bullet
from entities.factory import EnemyFactory
from entities.player import Player
from entities.strategies import DoubleShot, SpreadShot
from logic.scoring import ScoreBoard
from logic.spawner import WaveSpawner
from logic.world import World


def test_enemy_factory_creates_registered_types_and_rejects_unknown():
    factory = EnemyFactory(random.Random(1))
    scout = factory.create("scout", 100, -20)
    tank = factory.create("tank", 120, -20)
    assert scout.kind == "scout"
    assert scout.health.hp == 1
    assert tank.health.hp == 8
    with pytest.raises(ValueError):
        factory.create("not-an-enemy", 0, 0)


def test_weapon_strategies_return_expected_bullet_counts():
    double = DoubleShot().fire(100, 100, Team.PLAYER)
    spread = SpreadShot(count=5).fire(100, 100, Team.PLAYER)
    assert len(double) == 2
    assert len(spread) == 5
    assert all(bullet.velocity.vy < 0 for bullet in double + spread)


def test_world_player_bullet_kills_enemy_and_publishes_event():
    bus = EventBus()
    killed = []
    bus.subscribe(EnemyKilled, killed.append)
    world = World(bus, width=300, height=400)
    player = Player(150, 330)
    enemy = EnemyFactory(random.Random(2)).create("scout", 150, 200)
    world.spawn(player)
    world.spawn(enemy)
    world.spawn(Bullet(150, 200, 0, 0, Team.PLAYER))
    enemy_id = world.ecs.entity_id(enemy)
    world._resolve_collisions()
    world._remove_dead()
    assert not enemy.alive
    assert world.enemies == []
    assert len(killed) == 1 and killed[0].kind == "scout"
    assert world.ecs.get(enemy_id, type(enemy.position)) is None


def test_world_player_invulnerability_prevents_repeated_damage():
    bus = EventBus()
    hits = []
    bus.subscribe(PlayerHit, hits.append)
    world = World(bus, width=300, height=400)
    player = Player(150, 300)
    world.spawn(player)
    world.spawn(Bullet(150, 300, 0, 0, Team.ENEMY))
    world.spawn(Bullet(150, 300, 0, 0, Team.ENEMY))
    before = player.health.hp
    world._resolve_collisions()
    assert player.health.hp == before - 1
    assert len(hits) == 1
    assert player.invulnerable


def test_scoreboard_observes_kills_and_wave_events():
    from logic.events import WaveStarted

    bus = EventBus()
    board = ScoreBoard()
    board.connect(bus)
    bus.publish(EnemyKilled("scout", 10, 0, 0))
    bus.publish(WaveStarted(3))
    assert (board.score, board.kills, board.wave) == (10, 1, 3)
    board.disconnect(bus)
    bus.publish(EnemyKilled("tank", 80, 0, 0))
    assert board.score == 10


def test_headless_gameplay_simulation_runs_across_multiple_waves():
    rng = random.Random(2026)
    bus = EventBus()
    world = World(bus, width=800, height=640)
    player = Player(400, 560)
    world.spawn(player)
    spawner = WaveSpawner(EnemyFactory(rng), bus, rng, wave_pause=0.1)
    board = ScoreBoard()
    board.connect(bus)

    for _ in range(60 * 15):
        if player.alive:
            player.try_fire(world)
        world.update(1 / 60)
        spawner.update(1 / 60, world)

    assert spawner.wave >= 2
    assert player.health.hp > 0
    assert world.ecs.count(type(player.position)) >= 1
    assert board.score >= 0
