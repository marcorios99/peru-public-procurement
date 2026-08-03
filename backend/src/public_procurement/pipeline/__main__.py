from __future__ import annotations

import argparse
from pathlib import Path

from .download import run_download
from .discovery import run_discovery


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m public_procurement.pipeline")
    commands = parser.add_subparsers(dest="command", required=True)
    discover = commands.add_parser("discover-sources", help="Resuelve enlaces oficiales sin descargar XLSX.")
    discover.add_argument("--year", type=int, required=True)
    discover.add_argument("--catalog", type=Path, default=Path("configs/sources.yml"))
    discover.add_argument("--output", type=Path, default=None)
    download = commands.add_parser("download", help="Descarga XLSX resueltos y validados a data/raw.")
    download.add_argument("--year", type=int, required=True)
    download.add_argument("--catalog", type=Path, default=Path("configs/sources.yml"))
    download.add_argument("--source-manifest", type=Path, default=Path("data/manifests/source_links_2025.json"))
    download.add_argument("--output", type=Path, default=None)
    download.add_argument("--raw-root", type=Path, default=Path("data/raw"))
    download.add_argument("--dataset", type=str, default=None)
    args = parser.parse_args()
    if args.command == "discover-sources":
        return run_discovery(args.catalog, args.year, args.output)
    if args.command == "download":
        return run_download(args.catalog, args.source_manifest, args.year, args.raw_root, args.output or Path("data/manifests") / f"downloads_{args.year}.json", args.dataset)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
