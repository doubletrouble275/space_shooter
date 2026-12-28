from abc import ABC, abstractmethod


class GameState(ABC):
    """Одно состояние игры: меню, игра, пауза и так далее (паттерн State)."""

    def enter(self):
        pass

    def exit(self):
        pass

    def handle_event(self, event):
        pass

    @abstractmethod
    def update(self, dt):
        ...

    @abstractmethod
    def draw(self, surface):
        ...


# Backward-compatible name used by the concrete scene classes.
State = GameState


class StateMachine:
    """Стек состояний.

    Обновляется и получает события только верхнее состояние,
    а рисуются все по порядку, поэтому пауза может быть полупрозрачной
    поверх замершей игры.
    """

    def __init__(self):
        self._stack = []

    @property
    def current(self):
        return self._stack[-1] if self._stack else None

    def change(self, state):
        """Выкидывает весь стек и ставит одно новое состояние."""
        while self._stack:
            self._stack.pop().exit()
        self.push(state)

    def push(self, state):
        self._stack.append(state)
        state.enter()

    def pop(self):
        if self._stack:
            self._stack.pop().exit()

    def handle_event(self, event):
        if self.current:
            self.current.handle_event(event)

    def update(self, dt):
        if self.current:
            self.current.update(dt)

    def draw(self, surface):
        for state in list(self._stack):
            state.draw(surface)
