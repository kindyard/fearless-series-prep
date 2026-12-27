"""Command line for Fearless Series Prep."""

from __future__ import annotations

import argparse
import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .grid_loader import build_pack

ROOT = Path(__file__).resolve().parents[1]


def default_data_dir() -> Path:
    return Path(os.environ.get("STL_DATA_DIR", ROOT.parent.parent.parent / "hackathon-data" / "stl-hackathon-2026-grid-starter"))


def cmd_build(args: argparse.Namespace) -> int:
    data_dir = Path(args.data_dir)
    out = Path(args.out)
    pack = build_pack(data_dir)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(pack, indent=2) + "\n", encoding="utf-8")
    print(
        f"Wrote {pack['gameCount']} games from {pack['seriesCount']} series to {out}. "
        "Do not commit this file."
    )
    print("Skipped:", json.dumps(pack["skipped"]))
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    web = ROOT / "web"
    os.chdir(web)
    server = ThreadingHTTPServer((args.host, args.port), SimpleHTTPRequestHandler)
    print(f"Serving {web} at http://{args.host}:{args.port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="fearless-series-prep",
        description="Build a local League of Legends scout pack and open the draft desk.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    build = sub.add_parser("build", help="Read a local GRID starter clone and write a scout pack")
    build.add_argument("--data-dir", default=str(default_data_dir()))
    build.add_argument("--out", default=str(ROOT / "local-data" / "scout-pack.json"))
    build.set_defaults(func=cmd_build)

    serve = sub.add_parser("serve", help="Serve the draft desk locally")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8765)
    serve.set_defaults(func=cmd_serve)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
