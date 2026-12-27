"""Open GRID JSON Lines feeds, compressed or plain, without loading a whole file."""

from __future__ import annotations

import io
import json
import shutil
import subprocess
from collections.abc import Iterator
from pathlib import Path
from typing import Any


def open_text(path: Path):
    if path.suffix == ".zst" or path.name.endswith(".jsonl.zst"):
        try:
            from compression import zstd  # Python 3.14+

            return zstd.open(path, "rt", encoding="utf-8")
        except ImportError:
            pass
        try:
            import zstandard

            return zstandard.open(path, "rt", encoding="utf-8")
        except ImportError:
            pass
        zstd_bin = shutil.which("zstd")
        if not zstd_bin:
            raise RuntimeError(
                "Reading .zst feeds needs Python 3.14, the zstandard package, or the zstd command."
            )
        proc = subprocess.Popen(
            [zstd_bin, "-dc", str(path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        assert proc.stdout is not None
        return io.TextIOWrapper(proc.stdout, encoding="utf-8")
    return path.open("rt", encoding="utf-8")


def iter_envelopes(path: Path) -> Iterator[dict[str, Any]]:
    with open_text(path) as handle:
        for line in handle:
            line = line.strip()
            if line:
                yield json.loads(line)
