from __future__ import annotations

import argparse
from pathlib import Path

from .discovery import run_discovery


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m public_procurement.pipeline")
    commands = parser.add_subparsers(dest="command", required=True)
    discover = commands.add_parser("discover-sources", help="Resuelve enlaces oficiales sin descargar XLSX.")
    discover.add_argument("--year", type=int, required=True)
    discover.add_argument("--catalog", type=Path, default=Path("configs/sources.yml"))
    discover.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    if args.command == "discover-sources":
        return run_discovery(args.catalog, args.year, args.output)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
