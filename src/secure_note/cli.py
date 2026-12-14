"""Command-line interface for SecureNote CLI."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from secure_note.exceptions import SecureNoteError
from secure_note.exporter import export_note_to_markdown, export_notes_to_json
from secure_note.models import Note
from secure_note.storage import NoteRepository

DEFAULT_DB_PATH = Path("data") / "notes.db"
DEFAULT_EXPORT_DIR = Path("exports")


def _parse_tags_csv(raw_tags: str | None) -> list[str]:
    """Split a comma-separated tag argument into individual tag strings."""
    if raw_tags is None or not raw_tags.strip():
        return []
    return [part.strip() for part in raw_tags.split(",") if part.strip()]


def _format_note_summary(note: Note) -> str:
    """Format a single-line summary for list and search outputs."""
    tags_display = ", ".join(note.tags) if note.tags else "-"
    return f"[{note.id}] {note.title} (tags: {tags_display}) [{note.updated_at}]"


def _format_note_detail(note: Note) -> str:
    """Format full note metadata and body for the view command."""
    tags_display = ", ".join(note.tags) if note.tags else "none"
    return (
        f"ID: {note.id}\n"
        f"Title: {note.title}\n"
        f"Tags: {tags_display}\n"
        f"Created: {note.created_at}\n"
        f"Updated: {note.updated_at}\n"
        f"---\n"
        f"{note.content}"
    )


def build_parser() -> argparse.ArgumentParser:
    """Construct and configure the SecureNote CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="secure_note",
        description="SecureNote CLI: Manage local notes with validation and safety.",
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help="Path to SQLite database file (default: data/notes.db).",
    )
    parser.add_argument(
        "--export-dir",
        type=Path,
        default=DEFAULT_EXPORT_DIR,
        help="Directory for exported files (default: exports/).",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Create a new note.")
    add_parser.add_argument("--title", required=True, help="Note title.")
    add_parser.add_argument("--content", required=True, help="Note body text.")
    add_parser.add_argument(
        "--tags",
        default="",
        help="Comma-separated list of tags (e.g. work,security).",
    )

    list_parser = subparsers.add_parser("list", help="List all stored notes.")
    list_parser.add_argument(
        "--tag",
        default=None,
        help="Optional tag to filter notes.",
    )

    view_parser = subparsers.add_parser("view", help="View a note by ID.")
    view_parser.add_argument("note_id", type=int, help="ID of the note to display.")

    search_parser = subparsers.add_parser("search", help="Search notes by keyword.")
    search_parser.add_argument("query", help="Keyword to search for.")

    update_parser = subparsers.add_parser("update", help="Update an existing note.")
    update_parser.add_argument("note_id", type=int, help="ID of the note to update.")
    update_parser.add_argument("--title", default=None, help="New title.")
    update_parser.add_argument("--content", default=None, help="New body content.")
    update_parser.add_argument(
        "--tags",
        default=None,
        help="Comma-separated replacement tags (use '' to clear).",
    )

    delete_parser = subparsers.add_parser("delete", help="Delete a note by ID.")
    delete_parser.add_argument("note_id", type=int, help="ID of the note to delete.")

    export_parser = subparsers.add_parser("export", help="Export note(s) safely.")
    export_parser.add_argument(
        "note_id",
        type=int,
        nargs="?",
        default=None,
        help="Note ID to export (required for 'md'; optional for 'json').",
    )
    export_parser.add_argument(
        "--filename",
        required=True,
        help="Output filename inside export directory (e.g. report.md).",
    )
    export_parser.add_argument(
        "--format",
        choices=("md", "json"),
        default="md",
        help="Export format: 'md' or 'json' (default: md).",
    )

    return parser


def _dispatch_command(args: argparse.Namespace, repo: NoteRepository) -> str:
    """Execute the parsed CLI command and return user-facing stdout text."""
    if args.command == "add":
        note = repo.create_note(
            title=args.title,
            content=args.content,
            tags=_parse_tags_csv(args.tags),
        )
        return f"Created note [{note.id}]: {note.title}"

    if args.command == "list":
        notes = repo.list_notes(tag=args.tag)
        if not notes:
            return "No notes found."
        return "\n".join(_format_note_summary(note) for note in notes)

    if args.command == "view":
        note = repo.get_note(args.note_id)
        return _format_note_detail(note)

    if args.command == "search":
        notes = repo.search_notes(args.query)
        if not notes:
            return f"No notes matched '{args.query}'."
        return "\n".join(_format_note_summary(note) for note in notes)

    if args.command == "update":
        parsed_tags = _parse_tags_csv(args.tags) if args.tags is not None else None
        note = repo.update_note(
            args.note_id,
            title=args.title,
            content=args.content,
            tags=parsed_tags,
        )
        return f"Updated note [{note.id}]: {note.title}"

    if args.command == "delete":
        repo.delete_note(args.note_id)
        return f"Deleted note [{args.note_id}]."

    if args.command == "export":
        if args.format == "md":
            if args.note_id is None:
                raise SecureNoteError(
                    "Note ID is required when exporting in Markdown format."
                )
            note = repo.get_note(args.note_id)
            output_path = export_note_to_markdown(note, args.export_dir, args.filename)
            return f"Exported note [{note.id}] to {output_path}"

        notes = (
            [repo.get_note(args.note_id)]
            if args.note_id is not None
            else repo.list_notes()
        )
        output_path = export_notes_to_json(notes, args.export_dir, args.filename)
        return f"Exported {len(notes)} note(s) to {output_path}"

    raise SecureNoteError(f"Unsupported command: {args.command}")


def main(argv: Sequence[str] | None = None) -> int:
    """Run the SecureNote CLI entry point and return an OS exit code.

    Args:
        argv: Optional list of CLI argument strings (defaults to sys.argv[1:]).

    Returns:
        Exit code: 0 on success, 1 on domain/operational errors.
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        repo = NoteRepository(args.db)
        output = _dispatch_command(args, repo)
    except SecureNoteError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(output)
    return 0
