"""分离插件缓存，首次访问用硬链接复用原有资源，不改变回滚目录。"""

from pathlib import Path
from functools import lru_cache

from nonebot_plugin_localstore import get_cache_dir


@lru_cache(maxsize=2)
def preview_cache(subdir: str) -> Path:
    root = get_cache_dir("nonebot_plugin_awmc_chart_preview") / subdir
    legacy = get_cache_dir("nonebot_plugin_awmc_helper") / subdir
    if root.exists() or not legacy.is_dir() or legacy.is_symlink():
        root.mkdir(parents=True, exist_ok=True)
        return root
    root.mkdir(parents=True, exist_ok=True)
    # 只迁入可按 revision/ETag 再验证的资源。渲染器源码已变，旧 MP4 指纹失效。
    source = legacy / "chunithm-engine" if subdir == "chart_preview" else legacy
    if source.is_symlink():
        return root
    for entry in source.rglob("*"):
        relative = entry.relative_to(legacy)
        if (
            not entry.is_file()
            or entry.is_symlink()
            or any(p.startswith(".") for p in relative.parts)
        ):
            continue
        if entry.suffix in {".tmp", ".lock", ".sqlite", ".db"}:
            continue
        dest = root / relative
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.hardlink_to(entry)
        except OSError:
            # 跨文件系统、并发创建或资源已过期时由原有下载流程补齐。
            continue
    return root
