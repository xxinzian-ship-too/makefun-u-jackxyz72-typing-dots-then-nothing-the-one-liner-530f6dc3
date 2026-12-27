#!/usr/bin/env python3
"""Typing dots, then nothing: emit the one-liner as entry.txt."""

import os
import sys
import tempfile
from pathlib import Path

TEXT = 'Those typing dots vanished, so now I am eating toast over the sink, rehearsing replies to a message that apparently retired.'
MAX_CHARS = 140


def check_line(line: str) -> str:
    # Gate first, write second: nothing reaches disk unvalidated.
    if not line or line.strip() != line:
        raise ValueError("line must be non-empty without surrounding space")
    if "\n" in line or "\r" in line:
        raise ValueError("line must stay on a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"line is {len(line)} chars, limit is {MAX_CHARS}")
    return line


def output_dir() -> Path:
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return Path(raw) if raw else Path("/output")


def write_atomically(target: Path, payload: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(target.parent), prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, target)
        os.chmod(target, 0o644)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def main() -> int:
    line = check_line(TEXT)
    payload = line + "\n"
    target = output_dir() / "entry.txt"
    write_atomically(target, payload)
    read_back = target.read_text(encoding="utf-8")
    if read_back != payload:
        raise RuntimeError("read-back mismatch after writing entry.txt")
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
