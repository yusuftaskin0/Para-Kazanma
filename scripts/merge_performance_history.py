"""Merge and archive the append-only V8 performance history safely."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import os
from pathlib import Path

DEFAULT_DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def restore_history(data_dir: str | Path = DEFAULT_DATA_DIR) -> bool:
    """Expand the gzip archive and merge any plain-file tail without losing rows."""
    directory = Path(data_dir)
    archive = directory / "performance_history.jsonl.gz"
    plain = directory / "performance_history.jsonl"
    if not archive.exists():
        return plain.exists()
    directory.mkdir(parents=True, exist_ok=True)
    temporary = plain.with_name(plain.name + ".restore.tmp")
    seen: set[bytes] = set()
    try:
        with gzip.open(archive, "rb") as source, temporary.open("wb") as target:
            for line in source:
                target.write(line)
                seen.add(hashlib.sha256(line).digest())
            if plain.exists():
                with plain.open("rb") as tail:
                    for line in tail:
                        digest = hashlib.sha256(line).digest()
                        if digest not in seen:
                            target.write(line)
                            seen.add(digest)
        os.replace(temporary, plain)
    finally:
        if temporary.exists():
            temporary.unlink()
    return True


def compress_history(data_dir: str | Path = DEFAULT_DATA_DIR) -> bool:
    """Write a deterministic gzip archive atomically and remove the plain file."""
    directory = Path(data_dir)
    plain = directory / "performance_history.jsonl"
    archive = directory / "performance_history.jsonl.gz"
    if not plain.exists():
        return archive.exists()
    temporary = archive.with_name(archive.name + ".tmp")
    try:
        with plain.open("rb") as source, temporary.open("wb") as raw_target:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw_target, mtime=0) as target:
                while chunk := source.read(1024 * 1024):
                    target.write(chunk)
        os.replace(temporary, archive)
        plain.unlink()
    finally:
        if temporary.exists():
            temporary.unlink()
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("restore", "compress"))
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    args = parser.parse_args()
    changed = restore_history(args.data_dir) if args.action == "restore" else compress_history(args.data_dir)
    print(f"performance_history_{args.action}={'ok' if changed else 'no_file'}")


if __name__ == "__main__":
    main()
