#!/usr/bin/env python3
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.archive_engine import scan_to_database
from core.db import get_connection, init_database
from core.settings import load_settings


def main() -> int:
    settings = load_settings()
    init_database(settings["database_path"])
    conn = get_connection(settings["database_path"])
    try:
        summary = scan_to_database(conn, settings)
    finally:
        conn.close()
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
