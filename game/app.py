import logging

import pygame

from core.audio import AudioManager
from core.config import Config
from core.event_bus import EventBus
from core.game_loop import FixedStepLoop
from core.states import StateMachine
from core.storage import HighScoreStore

from infrastructure.assets import Assets
from .context import GameContext
from presentation.effects import Starfield
from presentation.renderer import GRAY, Renderer
from presentation.scenes import MenuState
from .sound import SoundEffects

log = logging.getLogger(__name__)


class Game:
    """Собирает все части вместе и крутит главный цикл."""

    def __init__(self):
        cfg = Config()
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption(cfg.title)
        self.screen = pygame.display.set_mode((cfg.width, cfg.height))
        self.clock = pygame.time.Clock()
        self.fps = cfg.fps
        self.running = False
        self.loop = FixedStepLoop(cfg.step)

        bus = EventBus()
        audio = AudioManager()
        self.sound = SoundEffects(audio)
        self.sound.connect(bus)

        self.ctx = GameContext(
            screen=self.screen,
            config=cfg,
            bus=bus,
            machine=StateMachine(),
            renderer=Renderer(Assets()),
            starfield=Starfield(cfg.width, cfg.height),
            store=HighScoreStore(),
            audio=audio,
            quit=self.stop,
        )
        self.ctx.machine.change(MenuState(self.ctx))

    def stop(self):
        self.running = False

    def run(self):
        self.running = True
        try:
            while self.running:
                frame_time = self.clock.tick(self.fps) / 1000
                self._handle_events()
                self.loop.advance(frame_time, self.ctx.machine.update)
                self._draw()
        finally:
            self.shutdown()

    def shutdown(self):
        self.sound.disconnect(self.ctx.bus)
        self.ctx.renderer.assets.close()
        AudioManager.reset()
        pygame.quit()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.stop()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F3:
                self.ctx.show_fps = not self.ctx.show_fps
            else:
                self.ctx.machine.handle_event(event)

    def _draw(self):
        self.ctx.machine.draw(self.screen)
        if self.ctx.show_fps:
            r = self.ctx.renderer
            r.text(self.screen, f"{self.clock.get_fps():.0f} FPS", r.font_small, GRAY,
                   topright=(self.screen.get_width() - 14, 44))
        pygame.display.flip()
