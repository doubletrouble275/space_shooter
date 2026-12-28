"""Background file reads for optional image assets.

Only file I/O runs in worker threads. Pygame surfaces are created later by the
main thread, avoiding display / SDL calls from worker threads.
"""
import logging
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path
from threading import Lock

log = logging.getLogger(__name__)


def _read_optional_file(path: Path) -> bytes | None:
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None
    except OSError as exc:
        log.warning("не удалось прочитать ресурс %s: %s", path, exc)
        return None


class AsyncAssetLoader:
    def __init__(self, max_workers: int = 2):
        if max_workers < 1:
            raise ValueError("max_workers должен быть не меньше 1")
        self._executor = ThreadPoolExecutor(
            max_workers=max_workers, thread_name_prefix="space-shooter-assets"
        )
        self._futures: dict[Path, Future] = {}
        self._lock = Lock()
        self._closed = False

    def submit(self, path) -> Future:
        target = Path(path)
        with self._lock:
            if self._closed:
                raise RuntimeError("загрузчик уже закрыт")
            future = self._futures.get(target)
            if future is None:
                future = self._executor.submit(_read_optional_file, target)
                self._futures[target] = future
            return future

    def shutdown(self, wait: bool = True) -> None:
        with self._lock:
            if self._closed:
                return
            self._closed = True
        self._executor.shutdown(wait=wait, cancel_futures=True)
