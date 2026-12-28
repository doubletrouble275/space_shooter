from dataclasses import dataclass
from typing import Any, Callable

from core.audio import AudioManager
from core.config import Config
from core.event_bus import EventBus
from core.states import StateMachine
from core.storage import HighScoreStore

from presentation.effects import Starfield
from presentation.renderer import Renderer


@dataclass
class GameContext:
    """Всё, что нужно сценам. Передаётся им в конструктор, глобальных переменных нет."""

    screen: Any
    config: Config
    bus: EventBus
    machine: StateMachine
    renderer: Renderer
    starfield: Starfield
    store: HighScoreStore
    audio: AudioManager
    quit: Callable[[], None]
    show_fps: bool = False
