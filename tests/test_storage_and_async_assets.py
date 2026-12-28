import json

from core.storage import HighScoreStore
from infrastructure.async_assets import AsyncAssetLoader


def test_high_score_store_loads_and_persists_best_result(tmp_path):
    path = tmp_path / "nested" / "highscore.json"
    store = HighScoreStore(path)
    assert store.best == 0
    assert store.submit(120)
    assert not store.submit(100)
    reloaded = HighScoreStore(path)
    assert reloaded.best == 120
    assert json.loads(path.read_text(encoding="utf-8")) == {"best": 120}


def test_high_score_store_tolerates_corrupt_file(tmp_path):
    path = tmp_path / "highscore.json"
    path.write_text("{broken", encoding="utf-8")
    assert HighScoreStore(path).best == 0


def test_async_asset_loader_reads_files_and_caches_futures(tmp_path):
    asset = tmp_path / "player.png"
    asset.write_bytes(b"not-decoded-here")
    loader = AsyncAssetLoader(max_workers=1)
    try:
        first = loader.submit(asset)
        second = loader.submit(asset)
        assert first is second
        assert first.result(timeout=2) == b"not-decoded-here"
        assert loader.submit(tmp_path / "missing.png").result(timeout=2) is None
    finally:
        loader.shutdown()


def test_async_asset_loader_rejects_submit_after_shutdown(tmp_path):
    loader = AsyncAssetLoader(max_workers=1)
    loader.shutdown()
    try:
        loader.submit(tmp_path / "x.png")
        assert False, "expected RuntimeError"
    except RuntimeError:
        pass
