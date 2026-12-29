"""Pebble worker 的导入无副作用入口。

本模块位于插件包外，Pebble spawn worker 反序列化任务时不会执行
``nonebot_plugin_awmc_helper.__init__``。真正进入渲染核心时再由
``_install_core_package_stubs`` 暴露最小包路径，避免子进程初始化 NoneBot。
"""

from __future__ import annotations

import os
import sys
import json
import types
from pathlib import Path
from dataclasses import dataclass
from importlib.util import find_spec


@dataclass(frozen=True, slots=True)
class RenderJob:
    """跨进程传输的纯数据渲染参数。"""

    music_id: int
    difficulty: int
    cache_dir: str
    out_path: str
    width: int
    height: int
    fps: int
    music_gain: float
    sfx_gain: float
    crf: int
    preset: str
    limit_seconds: float | None
    font_path: str | None
    ffmpeg: str | None
    hud_player_name: str = ""
    hud_avatar_png: bytes | None = None
    hud_font_path: str | None = None
    show_stage_background: bool = True
    stage_texture_tier: str | None = None
    stage_uploader_factory: str | None = "default"


@dataclass(frozen=True, slots=True)
class RevisionJob:
    """跨进程传输的远端版本复核参数。"""

    music_id: int
    difficulty: int
    cache_dir: str


def _write_process_marker(path: str) -> None:
    pid = os.getpid()
    pgid = os.getpgrp()
    target = Path(path)
    temporary = target.with_name(f".{target.name}.{pid}.tmp")
    temporary.write_text(
        json.dumps({"pid": pid, "pgid": pgid, "isolated": pgid == pid}),
        encoding="utf-8",
    )
    temporary.replace(target)


def _install_core_package_stubs() -> None:
    # spawn 子进程仅需包搜索路径，不得初始化 Bot 或启动定时任务。
    for name in ("nonebot_plugin_awmc_helper", "nonebot_plugin_awmc_chart_preview"):
        if name in sys.modules:
            continue
        spec = find_spec(name)
        if spec is None or not spec.submodule_search_locations:
            raise ImportError(name)
        root = Path(next(iter(spec.submodule_search_locations)))
        for suffix in ("", ".core") if name.endswith("_helper") else ("",):
            key = name + suffix
            module = types.ModuleType(key)
            module.__path__ = [str(root / suffix.lstrip("."))]
            module.__package__ = key
            sys.modules[key] = module


def run_job(marker: str, function, *args):
    """Pebble worker 最外层：先建立独立进程组，再执行实际任务。"""
    if os.name == "posix":
        try:
            os.setsid()
        except PermissionError:
            # 当前进程若已是组长，则其 PGID 已等于 PID；仍记录该组。
            pass
    _write_process_marker(marker)
    return function(*args)


def render_job(job: RenderJob):
    """在无 NoneBot 初始化的 worker 中执行整曲渲染。"""
    _install_core_package_stubs()
    from nonebot_plugin_awmc_chart_preview.chunithm.render.service import (
        ChartVideoOptions,
        render_chunithm_chart_video,
    )
    from nonebot_plugin_awmc_chart_preview.chunithm.render.stage_gpu_service import (
        deferred_stage_uploader_factory,
    )

    return render_chunithm_chart_video(
        music_id=job.music_id,
        difficulty=job.difficulty,
        cache_dir=Path(job.cache_dir),
        out_path=Path(job.out_path),
        options=ChartVideoOptions(
            width=job.width,
            height=job.height,
            fps=job.fps,
            music_gain=job.music_gain,
            sfx_gain=job.sfx_gain,
            crf=job.crf,
            preset=job.preset,
            limit_seconds=job.limit_seconds,
            show_stage_background=job.show_stage_background,
            stage_texture_tier=job.stage_texture_tier,
            hud_player_name=job.hud_player_name,
            hud_avatar_png=job.hud_avatar_png,
        ),
        font_path=Path(job.font_path) if job.font_path is not None else None,
        hud_font_path=(
            Path(job.hud_font_path) if job.hud_font_path is not None else None
        ),
        ffmpeg=job.ffmpeg,
        stage_upload_factory=deferred_stage_uploader_factory(
            job.stage_uploader_factory
        ),
    )


def revision_job(job: RevisionJob) -> str:
    """在无 NoneBot 初始化的 worker 中复核远端资源 revision。"""
    _install_core_package_stubs()
    from nonebot_plugin_awmc_chart_preview.chunithm.render.resources import (
        ChartResourceStore,
    )

    with ChartResourceStore(Path(job.cache_dir)) as store:
        return store.source_revision(job.music_id, job.difficulty)


__all__ = [
    "RenderJob",
    "RevisionJob",
    "render_job",
    "revision_job",
    "run_job",
]
