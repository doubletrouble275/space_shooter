import logging
from io import BytesIO
from pathlib import Path

import pygame

from core.config import Config
from .async_assets import AsyncAssetLoader

log = logging.getLogger(__name__)


def _surface(w, h):
    return pygame.Surface((w, h), pygame.SRCALPHA)


def _player():
    s = _surface(36, 44)
    pygame.draw.polygon(s, (255, 170, 50), [(13, 30), (18, 43), (23, 30)])  # огонь двигателя
    pygame.draw.polygon(s, (90, 200, 255), [(18, 0), (34, 36), (18, 29), (2, 36)])
    pygame.draw.polygon(s, (40, 110, 170), [(18, 0), (18, 29), (2, 36)])
    pygame.draw.circle(s, (240, 250, 255), (18, 17), 5)
    return s


def _scout():
    s = _surface(28, 28)
    pygame.draw.polygon(s, (230, 70, 70), [(14, 27), (0, 4), (14, 10), (28, 4)])
    pygame.draw.circle(s, (255, 220, 200), (14, 11), 3)
    return s


def _wasp():
    s = _surface(32, 32)
    pygame.draw.polygon(s, (240, 200, 60), [(16, 31), (2, 12), (8, 1), (16, 9), (24, 1), (30, 12)])
    pygame.draw.polygon(s, (120, 90, 20), [(16, 31), (10, 14), (22, 14)])
    return s


def _kamikaze():
    s = _surface(26, 34)
    pygame.draw.polygon(s, (200, 90, 230), [(13, 33), (0, 6), (13, 13), (26, 6)])
    pygame.draw.polygon(s, (255, 255, 255), [(13, 26), (9, 12), (17, 12)])
    return s


def _gunner():
    s = _surface(38, 36)
    pygame.draw.polygon(s, (80, 200, 120), [(19, 35), (2, 17), (8, 2), (30, 2), (36, 17)])
    pygame.draw.rect(s, (30, 90, 55), (15, 14, 8, 20))
    pygame.draw.circle(s, (230, 255, 235), (19, 12), 4)
    return s


def _tank():
    s = _surface(54, 50)
    pygame.draw.polygon(s, (150, 150, 175), [(27, 49), (3, 28), (8, 4), (46, 4), (51, 28)])
    pygame.draw.polygon(s, (95, 95, 120), [(27, 49), (15, 20), (39, 20)])
    pygame.draw.rect(s, (230, 140, 60), (10, 6, 8, 10))
    pygame.draw.rect(s, (230, 140, 60), (36, 6, 8, 10))
    return s


def _bullet_player():
    s = _surface(6, 18)
    pygame.draw.rect(s, (120, 240, 255), (0, 0, 6, 18), border_radius=3)
    return s


def _bullet_enemy():
    s = _surface(12, 12)
    pygame.draw.circle(s, (255, 90, 90), (6, 6), 6)
    pygame.draw.circle(s, (255, 220, 200), (6, 6), 3)
    return s


def _powerup_repair():
    s = _surface(24, 24)
    pygame.draw.circle(s, (60, 190, 100), (12, 12), 11)
    pygame.draw.rect(s, (255, 255, 255), (10, 5, 4, 14))
    pygame.draw.rect(s, (255, 255, 255), (5, 10, 14, 4))
    return s


def _powerup_weapon():
    s = _surface(24, 24)
    pygame.draw.circle(s, (240, 150, 40), (12, 12), 11)
    pygame.draw.polygon(s, (255, 255, 255), [(12, 4), (19, 13), (14, 13), (14, 20), (10, 20), (10, 13), (5, 13)])
    return s


DRAWERS = {
    "player": _player,
    "scout": _scout,
    "wasp": _wasp,
    "kamikaze": _kamikaze,
    "gunner": _gunner,
    "tank": _tank,
    "bullet_player": _bullet_player,
    "bullet_enemy": _bullet_enemy,
    "powerup_repair": _powerup_repair,
    "powerup_weapon": _powerup_weapon,
}


class Assets:
    """Спрайты по ключу. По умолчанию рисуются кодом, но если в assets/images
    лежит <ключ>.png (например, player.png), берётся эта картинка.
    """

    def __init__(self, images_dir=None):
        self.images_dir = Path(images_dir) if images_dir is not None else Config().images_dir
        self._cache = {}
        self._loader = AsyncAssetLoader(max_workers=2)
        self._pending = {
            key: self._loader.submit(self.images_dir / f"{key}.png")
            for key in DRAWERS
        }
        self._resolved = set()

    def get(self, key):
        if key not in DRAWERS:
            raise KeyError(f"нет спрайта для ключа {key!r}")
        self._promote_loaded(key)
        sprite = self._cache.get(key)
        if sprite is None:
            sprite = self._draw(key)
            self._cache[key] = sprite
        return sprite

    def _promote_loaded(self, key):
        """Apply completed background reads on the main (rendering) thread."""
        if key in self._resolved:
            return
        future = self._pending[key]
        if not future.done():
            return
        self._resolved.add(key)
        try:
            data = future.result()
        except Exception as exc:  # defensive boundary around worker failures
            log.warning("фоновая загрузка %s завершилась ошибкой: %s", key, exc)
            return
        if data is None:
            return
        path = self.images_dir / f"{key}.png"
        try:
            image = pygame.image.load(BytesIO(data), path.name)
        except (pygame.error, OSError) as exc:
            log.warning("не удалось загрузить %s: %s", path, exc)
            return
        if pygame.display.get_surface() is not None:
            image = image.convert_alpha()
        self._cache[key] = image

    def close(self):
        self._loader.shutdown()

    def _draw(self, key):
        drawer = DRAWERS.get(key)
        if drawer is None:
            raise KeyError(f"нет спрайта для ключа {key!r}")
        return drawer()
