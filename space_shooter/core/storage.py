import json
import logging
import os
from pathlib import Path
import tempfile

from .config import Config

log = logging.getLogger(__name__)


class HighScoreStore:
    """Хранит лучший результат в JSON-файле. Битый или отсутствующий файл не ломает игру."""

    def __init__(self, path=None):
        self.path = Path(path) if path is not None else Config().save_path
        self.best = self._load()

    def _load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return max(0, int(data["best"]))
        except FileNotFoundError:
            return 0
        except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
            log.warning("не удалось прочитать рекорд (%s): %s", self.path, exc)
            return 0

    def submit(self, score):
        """Запоминает результат, если он лучше прежнего. Возвращает True при новом рекорде."""
        if score <= self.best:
            return False
        self.best = score
        self._save()
        return True

    def _save(self):
        """Atomic replace prevents a partially written save after an interruption."""
        temporary = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", dir=self.path.parent,
                prefix=f".{self.path.name}.", suffix=".tmp", delete=False,
            ) as stream:
                temporary = Path(stream.name)
                json.dump({"best": self.best}, stream)
                stream.flush()
                os.fsync(stream.fileno())
            temporary.replace(self.path)
        except OSError as exc:
            log.warning("не удалось сохранить рекорд (%s): %s", self.path, exc)
            if temporary is not None:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass
