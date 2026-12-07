"""Tests for the incremental Takeout fingerprint cache."""

from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path

from typer.testing import CliRunner

from gphoto_manager.cli import app
from gphoto_manager.takeout.deduplicate import fingerprint_takeout

runner = CliRunner()


def test_fingerprint_stores_digests_and_reuses_matching_files(tmp_path: Path) -> None:
    root = tmp_path / "takeout"
    first = root / "First"
    nested = first / "nested"
    second = root / "Second"
    nested.mkdir(parents=True)
    second.mkdir(parents=True)
    (first / "one.jpg").write_bytes(b"one")
    (nested / "two.jpg").write_bytes(b"two")
    (second / "three.jpg").write_bytes(b"three")
    db_path = tmp_path / "fingerprints.sqlite"

    first_summary = fingerprint_takeout(root, db_path)
    second_summary = fingerprint_takeout(root, db_path)

    assert first_summary.albums == 2
    assert (first_summary.files, first_summary.hashed, first_summary.cached) == (
        3,
        3,
        0,
    )
    assert (second_summary.files, second_summary.hashed, second_summary.cached) == (
        3,
        0,
        3,
    )
    with sqlite3.connect(db_path) as connection:
        rows = connection.execute(
            "SELECT rel_path, sha256 FROM files ORDER BY rel_path"
        ).fetchall()
    assert rows == [
        ("nested/two.jpg", hashlib.sha256(b"two").hexdigest()),
        ("one.jpg", hashlib.sha256(b"one").hexdigest()),
        ("three.jpg", hashlib.sha256(b"three").hexdigest()),
    ]


def test_fingerprint_rehashes_changed_file(tmp_path: Path) -> None:
    root = tmp_path / "takeout"
    album = root / "Album"
    album.mkdir(parents=True)
    file_path = album / "photo.jpg"
    file_path.write_bytes(b"old")
    db_path = tmp_path / "fingerprints.sqlite"
    fingerprint_takeout(root, db_path)

    file_path.write_bytes(b"changed content")
    summary = fingerprint_takeout(root, db_path)

    assert (summary.hashed, summary.cached) == (1, 0)


def test_fingerprint_rejects_database_inside_root(tmp_path: Path) -> None:
    root = tmp_path / "takeout"
    root.mkdir()

    result = runner.invoke(
        app,
        [
            "takeout",
            "deduplicate",
            "fingerprint",
            str(root),
            "--db",
            str(root / "cache.sqlite"),
        ],
    )

    assert result.exit_code == 1
    assert "must not be inside ROOT" in result.output


def test_fingerprint_help_and_verbose_progress(tmp_path: Path) -> None:
    help_result = runner.invoke(
        app, ["takeout", "deduplicate", "fingerprint", "--help"]
    )
    assert help_result.exit_code == 0
    assert "--db" in help_result.output

    root = tmp_path / "takeout"
    album = root / "Album"
    album.mkdir(parents=True)
    (album / "photo.jpg").write_bytes(b"photo")
    result = runner.invoke(
        app,
        [
            "-v",
            "takeout",
            "deduplicate",
            "fingerprint",
            str(root),
            "--db",
            str(tmp_path / "cache.sqlite"),
        ],
    )

    assert result.exit_code == 0, result.output
    assert "Hashed: Album/photo.jpg" in result.stderr


def test_fingerprint_root_iterdir_os_error(tmp_path: Path, monkeypatch) -> None:
    root = tmp_path / "takeout"
    root.mkdir()
    db_path = tmp_path / "fingerprints.sqlite"

    def mock_iterdir(self):
        raise PermissionError("Permission denied")

    monkeypatch.setattr(Path, "iterdir", mock_iterdir)

    result = runner.invoke(
        app,
        [
            "takeout",
            "deduplicate",
            "fingerprint",
            str(root),
            "--db",
            str(db_path),
        ],
    )

    assert result.exit_code == 1
    assert "Cannot scan" in result.output or "Permission denied" in result.output


def test_fingerprint_skips_symlinked_album_targeting_database(tmp_path: Path) -> None:
    root = tmp_path / "takeout"
    root.mkdir()
    valid_album = root / "ValidAlbum"
    valid_album.mkdir()
    (valid_album / "photo.jpg").write_bytes(b"photo")

    db_path = tmp_path / "cache" / "fingerprints.sqlite"
    db_path.parent.mkdir(parents=True)

    symlink_album = root / "SymlinkAlbum"
    try:
        symlink_album.symlink_to(db_path.parent, target_is_directory=True)
    except OSError:
        import pytest

        pytest.skip("Symlinks not supported in test environment")

    summary = fingerprint_takeout(root, db_path)
    assert summary.albums == 1
    assert summary.files == 1
    assert summary.hashed == 1
