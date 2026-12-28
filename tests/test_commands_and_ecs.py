from logic.commands import CommandHistory, MoveCommand
from logic.ecs import ComponentStore
from entities.components import Collider, Health, Position, Velocity
from entities.player import Player


class DummyWorld:
    pass


def test_command_history_undoes_last_movement():
    player = Player(20, 30)
    history = CommandHistory(limit=2)
    history.execute(MoveCommand(1, 0), player, DummyWorld())
    player.position.x = 45  # simulate the movement step
    assert history.undo(player, DummyWorld())
    assert (player.position.x, player.position.y) == (20, 30)
    assert not history.undo(player, DummyWorld())


def test_command_history_is_bounded():
    player = Player(20, 30)
    history = CommandHistory(limit=2)
    for _ in range(3):
        history.execute(MoveCommand(1, 0), player, DummyWorld())
    assert len(history) == 2


def test_component_store_registers_and_queries_game_object_components():
    player = Player(100, 200)
    store = ComponentStore()
    entity_id = store.attach(player)
    assert store.entity_id(player) == entity_id
    assert store.get(entity_id, Position) is player.position
    assert store.query(Position, Velocity, Health, Collider)
    store.detach(player)
    assert store.get(entity_id, Position) is None
    assert store.query(Position, Velocity, Health, Collider) == []


def test_component_store_supports_standalone_entities():
    store = ComponentStore()
    entity_id = store.create_entity(Position(1, 2), Velocity(3, 4))
    rows = store.query(Position, Velocity)
    assert len(rows) == 1
    assert rows[0][0] == entity_id
    assert rows[0][1].x == 1
    store.remove_entity(entity_id)
    assert store.count(Position) == 0
