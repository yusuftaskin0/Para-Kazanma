import gzip
from pathlib import Path

from scripts.merge_performance_history import compress_history, restore_history


def test_restore_merges_plain_tail_with_archive_without_duplicate_rows(tmp_path: Path):
    archive = tmp_path / "performance_history.jsonl.gz"
    plain = tmp_path / "performance_history.jsonl"
    original = b'{"checkpoint":1}\n{"checkpoint":2}\n'
    tail = b'{"checkpoint":2}\n{"checkpoint":3}\n'
    with gzip.open(archive, "wb") as stream:
        stream.write(original)
    plain.write_bytes(tail)
    assert restore_history(tmp_path) is True
    assert plain.read_bytes() == b'{"checkpoint":1}\n{"checkpoint":2}\n{"checkpoint":3}\n'


def test_compress_is_round_trip_safe_and_removes_plain_file(tmp_path: Path):
    plain = tmp_path / "performance_history.jsonl"
    archive = tmp_path / "performance_history.jsonl.gz"
    expected = b'{"checkpoint":1}\n{"checkpoint":2}\n'
    plain.write_bytes(expected)
    assert compress_history(tmp_path) is True
    assert not plain.exists()
    with gzip.open(archive, "rb") as stream:
        assert stream.read() == expected


def test_restore_without_archive_keeps_existing_plain_history(tmp_path: Path):
    plain = tmp_path / "performance_history.jsonl"
    expected = b'{"checkpoint":1}\n'
    plain.write_bytes(expected)
    assert restore_history(tmp_path) is True
    assert plain.read_bytes() == expected
