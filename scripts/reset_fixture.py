#!/usr/bin/env python3
import os
import shutil
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.db import init_database
from core.settings import load_settings


FIXTURE_TIMESTAMP = 1772298060


DEMO_FILES = {
    "lm802/lm802.4/802.4.5/output/802_4_5_11_openLLM-2-close.mp4": "demo mp4 content for web fixture scan\n",
    "lm802/lm802.4/802.4.5/subtitle/4.5.11/802_4_5_11_openLLM-2-close_zh.srt": "1\n00:00:00,000 --> 00:00:02,000\n这是视频创作归档工具的最小演示字幕。\n",
    "lm802/lm802.4/802.4.5/cover/802.4.5.11_cover.jpg": "demo cover content\n",
    "lm802/lm802.4/802.4.5/cover/legacy.psd": "demo psd content\n",
    "lm802/lm802.4/802.4.5/resource/video/4.5.11/2026-03-25-15-30-49.mp4": "demo resource video content\n",
    "lm802/lm802_common/logo.png": "demo common logo content\n",
}


def main() -> int:
    settings = load_settings(str(PROJECT_ROOT / "config" / "app.fixture.json"))
    source_root = Path(settings["source_root"])
    backup_root = Path(settings["backup_root"])
    database_path = Path(settings["database_path"])

    if source_root.exists():
        shutil.rmtree(source_root)
    if backup_root.exists():
        shutil.rmtree(backup_root)
    if database_path.exists():
        database_path.unlink()

    source_root.mkdir(parents=True, exist_ok=True)
    backup_root.mkdir(parents=True, exist_ok=True)

    for rel_path, content in DEMO_FILES.items():
        file_path = source_root / rel_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
        os.utime(file_path, (FIXTURE_TIMESTAMP, FIXTURE_TIMESTAMP))

    init_database(str(database_path))
    print(f"已重置 demo 数据: {source_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
