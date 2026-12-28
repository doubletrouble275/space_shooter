import pygame

from core.states import State
from entities.factory import EnemyFactory
from entities.player import Player

from logic.drops import DropSystem
from presentation.effects import ParticleSystem
from logic.events import PlayerDied, WaveStarted
from presentation.input import InputHandler
from logic.commands import CommandHistory, MoveCommand
from presentation.renderer import BACKGROUND, GRAY, WHITE, YELLOW
from logic.scoring import ScoreBoard
from logic.spawner import WaveSpawner
from logic.world import World

START_KEYS = (pygame.K_RETURN, pygame.K_SPACE)
PAUSE_KEYS = (pygame.K_p, pygame.K_ESCAPE)
GAME_OVER_DELAY = 1.5  # сколько секунд смотрим на взрыв, прежде чем показать итог
BANNER_TIME = 2.0


class MenuState(State):
    def __init__(self, ctx):
        self.ctx = ctx

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in START_KEYS:
            self.ctx.machine.change(PlayState(self.ctx))
        elif event.key == pygame.K_ESCAPE:
            self.ctx.quit()

    def update(self, dt):
        self.ctx.starfield.update(dt)

    def draw(self, surface):
        r = self.ctx.renderer
        cx = surface.get_width() // 2
        surface.fill(BACKGROUND)
        self.ctx.starfield.draw(surface)
        r.text(surface, "SPACE SHOOTER", r.font_big, WHITE, center=(cx, 190))
        r.text(surface, "ENTER - start game", r.font_mid, WHITE, center=(cx, 320))
        r.text(surface, "ESC - quit", r.font_small, GRAY, center=(cx, 365))
        r.text(surface, f"Best score: {self.ctx.store.best}", r.font_mid, GRAY, center=(cx, 440))
        r.text(surface, "Arrows / WASD - move, SPACE - fire, Z - undo, P - pause, M - mute", r.font_small, GRAY,
               center=(cx, surface.get_height() - 40))


class PlayState(State):
    def __init__(self, ctx, rng=None, keys=pygame.key.get_pressed):
        self.ctx = ctx
        self.rng = rng
        self.keys = keys  # откуда брать нажатые клавиши, в тестах подменяется
        self.input = InputHandler()
        self.command_history = CommandHistory(limit=180)
        self.banner_text = ""
        self.banner_timer = 0.0
        self.death_timer = None

    def enter(self):
        bus = self.ctx.bus
        self.world = World(
            bus,
            width=self.ctx.screen.get_width(),
            height=self.ctx.screen.get_height(),
        )
        cfg = self.ctx.config
        self.player = Player(
            self.world.width / 2,
            self.world.height - 80,
            hp=cfg.player_hp,
            speed=cfg.player_speed,
            cooldown=cfg.player_cooldown,
            invulnerable_time=cfg.invulnerable_time,
        )
        self.world.spawn(self.player)

        self.spawner = WaveSpawner(EnemyFactory(self.rng), bus, self.rng)
        self.board = ScoreBoard()
        self.drops = DropSystem(self.world, self.rng, chance=cfg.drop_chance)
        self.particles = ParticleSystem(self.rng)

        # всё, что слушает шину, подключаем здесь и отключаем в exit(),
        # иначе после рестарта старые подписчики продолжат получать события
        self._listeners = (self.board, self.drops, self.particles)
        for listener in self._listeners:
            listener.connect(bus)
        bus.subscribe(WaveStarted, self._on_wave)
        bus.subscribe(PlayerDied, self._on_player_died)

    def exit(self):
        bus = self.ctx.bus
        for listener in self._listeners:
            listener.disconnect(bus)
        bus.unsubscribe(WaveStarted, self._on_wave)
        bus.unsubscribe(PlayerDied, self._on_player_died)

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in PAUSE_KEYS:
            self.ctx.machine.push(PauseState(self.ctx))
        elif event.key == pygame.K_m:
            self.ctx.audio.toggle_mute()
        elif event.key == pygame.K_z and self.player.alive:
            self.command_history.undo(self.player, self.world)

    def update(self, dt):
        if self.player.alive:
            commands = self.input.commands(self.keys())
            moves = [command for command in commands if isinstance(command, MoveCommand)]
            if moves:
                # Combine all pressed directions into one reversible action per tick.
                self.command_history.execute(
                    MoveCommand(sum(cmd.dx for cmd in moves), sum(cmd.dy for cmd in moves)),
                    self.player,
                    self.world,
                )
            for command in commands:
                if not isinstance(command, MoveCommand):
                    command.execute(self.player, self.world)

        self.world.update(dt)
        self.spawner.update(dt, self.world)
        self.particles.update(dt)
        self.ctx.starfield.update(dt)

        if self.banner_timer > 0:
            self.banner_timer -= dt

        if self.death_timer is not None:
            self.death_timer -= dt
            if self.death_timer <= 0:
                self.ctx.machine.change(GameOverState(self.ctx, self.board.score, self.board.wave))

    def draw(self, surface):
        r = self.ctx.renderer
        surface.fill(BACKGROUND)
        self.ctx.starfield.draw(surface)
        r.draw_world(surface, self.world)
        self.particles.draw(surface)
        r.draw_hud(surface, self.board, self.player, self.ctx.store.best)
        if self.banner_timer > 0:
            r.text(surface, self.banner_text, r.font_big, YELLOW,
                   center=(surface.get_width() // 2, 170))

    def _on_wave(self, event):
        self.banner_text = f"WAVE {event.number}"
        self.banner_timer = BANNER_TIME

    def _on_player_died(self, event):
        if self.death_timer is None:
            self.death_timer = GAME_OVER_DELAY


class PauseState(State):
    """Пауза лежит поверх игры в стеке: игра под ней не обновляется, но рисуется."""

    def __init__(self, ctx):
        self.ctx = ctx

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in PAUSE_KEYS:
            self.ctx.machine.pop()
        elif event.key == pygame.K_q:
            self.ctx.machine.change(MenuState(self.ctx))

    def update(self, dt):
        pass

    def draw(self, surface):
        r = self.ctx.renderer
        cx, cy = surface.get_width() // 2, surface.get_height() // 2
        r.dim(surface)
        r.text(surface, "PAUSED", r.font_big, WHITE, center=(cx, cy - 40))
        r.text(surface, "P / ESC - resume, Q - menu", r.font_small, GRAY, center=(cx, cy + 20))


class GameOverState(State):
    def __init__(self, ctx, score, wave):
        self.ctx = ctx
        self.score = score
        self.wave = wave
        self.new_record = False

    def enter(self):
        self.new_record = self.ctx.store.submit(self.score)

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_RETURN:
            self.ctx.machine.change(PlayState(self.ctx))
        elif event.key == pygame.K_ESCAPE:
            self.ctx.machine.change(MenuState(self.ctx))

    def update(self, dt):
        self.ctx.starfield.update(dt)

    def draw(self, surface):
        r = self.ctx.renderer
        cx = surface.get_width() // 2
        surface.fill(BACKGROUND)
        self.ctx.starfield.draw(surface)
        r.text(surface, "GAME OVER", r.font_big, WHITE, center=(cx, 170))
        r.text(surface, f"Score: {self.score}", r.font_mid, WHITE, center=(cx, 280))
        r.text(surface, f"Reached wave {self.wave}", r.font_mid, GRAY, center=(cx, 325))
        if self.new_record:
            r.text(surface, "NEW RECORD!", r.font_mid, YELLOW, center=(cx, 385))
        else:
            r.text(surface, f"Best score: {self.ctx.store.best}", r.font_mid, GRAY, center=(cx, 385))
        r.text(surface, "ENTER - play again, ESC - menu", r.font_small, GRAY, center=(cx, 470))
