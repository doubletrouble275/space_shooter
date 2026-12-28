from dataclasses import dataclass

from core.event_bus import EventBus
from core.states import State, StateMachine


@dataclass(frozen=True)
class Ping:
    value: int


class FakeState(State):
    def __init__(self):
        self.entered = 0
        self.exited = 0
        self.updated = []
        self.drawn = []

    def enter(self):
        self.entered += 1

    def exit(self):
        self.exited += 1

    def update(self, dt):
        self.updated.append(dt)

    def draw(self, surface):
        self.drawn.append(surface)


def test_event_bus_prevents_duplicate_subscriptions():
    bus = EventBus()
    received = []
    handler = received.append
    bus.subscribe(Ping, handler)
    bus.subscribe(Ping, handler)
    assert bus.count(Ping) == 1
    bus.publish(Ping(7))
    assert received == [Ping(7)]


def test_event_bus_allows_unsubscribe_during_publish():
    bus = EventBus()
    received = []

    def first(event):
        received.append(("first", event.value))
        bus.unsubscribe(Ping, first)

    def second(event):
        received.append(("second", event.value))

    bus.subscribe(Ping, first)
    bus.subscribe(Ping, second)
    bus.publish(Ping(1))
    bus.publish(Ping(2))
    assert received == [("first", 1), ("second", 1), ("second", 2)]


def test_state_machine_push_pop_and_change_lifecycle():
    machine = StateMachine()
    menu = FakeState()
    pause = FakeState()
    machine.change(menu)
    machine.push(pause)
    machine.update(0.1)
    machine.draw("screen")
    assert machine.current is pause
    assert menu.updated == []
    assert menu.drawn == ["screen"]
    assert pause.updated == [0.1]
    assert pause.drawn == ["screen"]
    machine.pop()
    assert machine.current is menu
    assert pause.exited == 1
    game_over = FakeState()
    machine.change(game_over)
    assert menu.exited == 1
    assert machine.current is game_over
    assert game_over.entered == 1


def test_state_alias_exposes_explicit_game_state_abstraction():
    from core.states import GameState

    assert State is GameState
    assert issubclass(FakeState, GameState)
