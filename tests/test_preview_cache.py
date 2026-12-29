"""拆仓后资源复用及回滚隔离。"""


def test_cache_reuse(tmp_path, monkeypatch):
    from nonebot_plugin_awmc_chart_preview import cache

    monkeypatch.setattr(cache, "get_cache_dir", lambda name: tmp_path / name)
    cache.preview_cache.cache_clear()
    try:
        old = tmp_path / "nonebot_plugin_awmc_helper/chart_preview"
        engine = old / "chunithm-engine"
        engine.mkdir(parents=True)
        (old / "stale.mp4").write_bytes(b"old")
        (engine / "a.bin").write_bytes(b"resource")
        new = cache.preview_cache("chart_preview")
        assert new != old
        assert not (new / "stale.mp4").exists()
        target = new / "chunithm-engine/a.bin"
        assert target.read_bytes() == b"resource"
        target.unlink()
        assert (engine / "a.bin").read_bytes() == b"resource"
    finally:
        cache.preview_cache.cache_clear()
