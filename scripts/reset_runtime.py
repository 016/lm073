#!/usr/bin/env python3
import shutil
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.db import init_database
from core.settings import load_settings


def clear_dir(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def main() -> int:
    settings = load_settings()
    database_path = Path(settings["database_path"])
    runtime_root = database_path.parent.parent
    logs_root = runtime_root / "logs"

    if database_path.exists():
        database_path.unlink()
    database_path.parent.mkdir(parents=True, exist_ok=True)
    clear_dir(logs_root)

    init_database(str(database_path))
    print(f"已重置 runtime 数据: {runtime_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
