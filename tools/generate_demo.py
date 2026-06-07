from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from generator import build_package, load_demo_input  # noqa: E402


def main() -> None:
    package = build_package(load_demo_input())
    print(json.dumps(package.__dict__, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
