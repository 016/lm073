#!/usr/bin/env python3
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.db import init_database
from core.settings import load_settings


def main() -> int:
    settings = load_settings()
    init_database(settings["database_path"])
    print(f"数据库已初始化: {settings['database_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
