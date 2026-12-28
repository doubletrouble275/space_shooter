import array
import logging
import random
import threading

import pygame

log = logging.getLogger(__name__)

# имя звука: (частота в начале, частота в конце, длина в секундах, громкость, шум)
SOUNDS = {
    "shot": (900, 300, 0.08, 0.12, False),
    "boom": (200, 40, 0.30, 0.35, True),
    "hit": (220, 70, 0.25, 0.35, False),
    "power": (400, 1000, 0.18, 0.20, False),
    "wave": (300, 600, 0.35, 0.18, False),
}


def synth(rate, channels, f_start, f_end, length, volume, noise=False):
    """Собирает короткий 16-битный звук: прямоугольная волна со сдвигом частоты или шум."""
    total = int(rate * length)
    data = array.array("h")
    phase = 0.0
    for i in range(total):
        k = i / total
        phase += (f_start + (f_end - f_start) * k) / rate
        if noise:
            wave = random.uniform(-1.0, 1.0)
        else:
            wave = 1.0 if phase % 1.0 < 0.5 else -1.0
        value = int(wave * (1.0 - k) * volume * 32767)
        data.extend([value] * channels)
    return data.tobytes()


class AudioManager:
    """Менеджер звука (Singleton). Звуки генерируются кодом, файлы не нужны.

    Если звуковой карты нет, просто молчит и ничего не ломает.
    """

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    obj = super().__new__(cls)
                    obj._setup()
                    cls._instance = obj
        return cls._instance

    def _setup(self):
        self.enabled = False
        self.muted = False
        self._sounds = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(22050, -16, 1, 512)
            rate, fmt, channels = pygame.mixer.get_init()
            if fmt != -16:
                raise pygame.error("поддерживается только 16-битный микшер")
            for name, params in SOUNDS.items():
                self._sounds[name] = pygame.mixer.Sound(buffer=synth(rate, channels, *params))
            self.enabled = True
        except pygame.error as exc:
            log.warning("звук отключён: %s", exc)

    def play(self, name):
        if not self.enabled or self.muted:
            return
        sound = self._sounds.get(name)
        if sound is None:
            return
        try:
            sound.play()
        except pygame.error:
            pass

    def toggle_mute(self):
        self.muted = not self.muted

    @classmethod
    def reset(cls):
        """Забывает единственный экземпляр (для тестов и после pygame.quit())."""
        with cls._lock:
            cls._instance = None
