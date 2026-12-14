"""End-to-end tests for the SecureNote CLI."""

from pathlib import Path

import pytest

from secure_note.cli import main


def test_cli_full_lifecycle(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify add, list, view, search, update, export, and delete via CLI."""
    db_file = tmp_path / "cli.db"
    exports = tmp_path / "out"
    base_args = ["--db", str(db_file), "--export-dir", str(exports)]

    assert (
        main([*base_args, "add", "--title", "Rule Demo", "--content", "Follow PEP 8"])
        == 0
    )
    assert "Created note [1]: Rule Demo" in capsys.readouterr().out

    assert main([*base_args, "list"]) == 0
    assert "[1] Rule Demo" in capsys.readouterr().out

    assert main([*base_args, "view", "1"]) == 0
    assert "Follow PEP 8" in capsys.readouterr().out

    assert main([*base_args, "search", "PEP 8"]) == 0
    assert "[1] Rule Demo" in capsys.readouterr().out

    assert main([*base_args, "update", "1", "--tags", "clean,tested"]) == 0
    assert "Updated note [1]" in capsys.readouterr().out

    assert (
        main(
            [*base_args, "export", "1", "--filename", "rule_demo.md", "--format", "md"]
        )
        == 0
    )
    capsys.readouterr()
    assert (exports / "rule_demo.md").exists()

    assert main([*base_args, "delete", "1"]) == 0
    assert "Deleted note [1]." in capsys.readouterr().out


def test_cli_returns_nonzero_without_traceback_on_domain_errors(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Validation, missing-note, and security errors return exit code 1 cleanly."""
    db_file = tmp_path / "err.db"
    exports = tmp_path / "out"
    base_args = ["--db", str(db_file), "--export-dir", str(exports)]

    # ValidationError: blank title
    assert main([*base_args, "add", "--title", "  ", "--content", "Body"]) == 1
    assert "Error:" in capsys.readouterr().err

    # NotFoundError: missing ID
    assert main([*base_args, "view", "42"]) == 1
    assert "Error: Note with ID 42 was not found." in capsys.readouterr().err

    # SecurityError: traversal during export
    assert main([*base_args, "add", "--title", "Safe", "--content", "Note"]) == 0
    capsys.readouterr()
    assert (
        main([*base_args, "export", "1", "--filename", "../hack.md", "--format", "md"])
        == 1
    )
    assert "Error:" in capsys.readouterr().err
