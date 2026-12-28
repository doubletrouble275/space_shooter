import threading
from pathlib import Path


class Config:
    """Настройки игры. Singleton: конфиг нужен всем подряд, и он должен быть один."""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    obj = super().__new__(cls)
                    obj._set_defaults()
                    cls._instance = obj
        return cls._instance

    def _set_defaults(self):
        self.title = "Space Shooter"
        self.width = 800
        self.height = 640
        self.fps = 60
        self.step = 1 / 60  # шаг игровой логики

        self.player_hp = 5
        self.player_speed = 320
        self.player_cooldown = 0.2
        self.invulnerable_time = 1.2
        self.drop_chance = 0.12

        self.root = Path(__file__).resolve().parent.parent
        self.images_dir = self.root / "assets" / "images"
        self.save_path = self.root / "highscore.json"

    @classmethod
    def reset(cls):
        """Сбрасывает конфиг к значениям по умолчанию. Нужно в основном для тестов."""
        with cls._lock:
            cls._instance = None
