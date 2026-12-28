import pygame

from infrastructure.assets import Assets

BACKGROUND = (8, 10, 24)
WHITE = (240, 240, 245)
GRAY = (140, 145, 165)
GREEN = (80, 210, 120)
YELLOW = (240, 200, 70)
DARK = (60, 65, 80)


class Renderer:
    """Рисует мир и интерфейс. Сам ничего не считает: только смотрит на данные и рисует."""

    def __init__(self, assets=None):
        self.assets = assets or Assets()
        self.font_big = pygame.font.Font(None, 72)
        self.font_mid = pygame.font.Font(None, 40)
        self.font_small = pygame.font.Font(None, 24)

    def text(self, surface, text, font, color, center=None, topleft=None, topright=None):
        image = font.render(text, True, color)
        rect = image.get_rect()
        if center is not None:
            rect.center = center
        elif topright is not None:
            rect.topright = topright
        elif topleft is not None:
            rect.topleft = topleft
        surface.blit(image, rect)
        return rect

    def dim(self, surface, alpha=150):
        """Затемняет всё нарисованное до этого (для паузы и экрана конца игры)."""
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, alpha))
        surface.blit(overlay, (0, 0))

    def draw_world(self, surface, world):
        for obj in world.drawables():
            # после попадания корабль мигает
            if obj is world.player and obj.invulnerable and int(world.time * 12) % 2 == 0:
                continue
            sprite = self.assets.get(obj.sprite_key)
            rect = sprite.get_rect(center=(round(obj.position.x), round(obj.position.y)))
            surface.blit(sprite, rect)

    def draw_hud(self, surface, board, player, best):
        w, h = surface.get_size()
        self.text(surface, f"Score: {board.score}", self.font_mid, WHITE, topleft=(14, 10))
        self.text(surface, f"Best: {max(best, board.score)}", self.font_small, GRAY, topleft=(14, 44))
        self.text(surface, f"Wave {board.wave}", self.font_mid, WHITE, topright=(w - 14, 10))

        for i in range(player.health.max_hp):
            color = GREEN if i < player.health.hp else DARK
            pygame.draw.rect(surface, color, (14 + i * 22, h - 28, 18, 12), border_radius=3)
        self.text(surface, f"Weapon Lv.{player.weapon_level + 1}", self.font_small, YELLOW,
                  topright=(w - 14, h - 30))
