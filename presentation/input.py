import pygame

from logic.commands import FireCommand, MoveCommand

LEFT = MoveCommand(-1, 0)
RIGHT = MoveCommand(1, 0)
UP = MoveCommand(0, -1)
DOWN = MoveCommand(0, 1)

DEFAULT_BINDINGS = {
    pygame.K_LEFT: LEFT,
    pygame.K_a: LEFT,
    pygame.K_RIGHT: RIGHT,
    pygame.K_d: RIGHT,
    pygame.K_UP: UP,
    pygame.K_w: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_s: DOWN,
    pygame.K_SPACE: FireCommand(),
}


class InputHandler:
    """Переводит зажатые клавиши в список команд."""

    def __init__(self, bindings=None):
        self.bindings = dict(bindings or DEFAULT_BINDINGS)

    def commands(self, pressed):
        """pressed - результат pygame.key.get_pressed() или любой объект, который индексируется кодом клавиши."""
        return [cmd for key, cmd in self.bindings.items() if pressed[key]]
