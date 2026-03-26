#!/usr/bin/env python3
import sys
from pathlib import Path
from typing import Sequence


PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.security import hash_password


def main(argv: Sequence[str]) -> int:
    if len(argv) != 2:
        print("用法: python3 scripts/hash_password.py 'your-password'")
        return 1
    print(hash_password(argv[1]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
