from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .journal import Journal, JournalError, STATUSES

DEFAULT_PATH = Path.home() / ".vice-city-fieldnotes.json"
STATUS_LABELS = {"planned": "PLANNED", "in-progress": "IN PROGRESS", "done": "DONE"}


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(
        prog="vice-notes",
        description="Unofficial, local-only, spoiler-aware playthrough notes. No game files or network access.",
    )
    root.add_argument("--data-file", type=Path, default=DEFAULT_PATH, help="Local journal JSON file")
    commands = root.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="Add a player-created goal or note")
    add.add_argument("title")
    add.add_argument("--category", default="custom", choices=("story", "side", "exploration", "collection", "custom"))
    add.add_argument("--region", default="")
    add.add_argument("--note", default="")
    add.add_argument("--priority", type=int, choices=(1, 2, 3), default=2, help="1=high, 2=normal, 3=low")
    add.add_argument("--tags", default="", help="Comma-separated tags")
    add.add_argument("--spoiler", action="store_true", help="Hide this entry from default views")

    listing = commands.add_parser("list", help="List goals; spoiler entries are hidden by default")
    listing.add_argument("--show-spoilers", action="store_true")
    listing.add_argument("--status", choices=tuple(sorted(STATUSES)))
    listing.add_argument("--category")
    listing.add_argument("--region")
    listing.add_argument("--tag")
    listing.add_argument("--search", help="Search titles, notes, regions, categories, and tags")
    listing.add_argument("--sort", choices=("priority", "recent"), default="priority")

    edit = commands.add_parser("edit", help="Edit a goal")
    edit.add_argument("id")
    edit.add_argument("--title")
    edit.add_argument("--category", choices=("story", "side", "exploration", "collection", "custom"))
    edit.add_argument("--region")
    edit.add_argument("--note")
    edit.add_argument("--priority", type=int, choices=(1, 2, 3))
    edit.add_argument("--tags", help="Replace tags with a comma-separated list")
    spoiler = edit.add_mutually_exclusive_group()
    spoiler.add_argument("--spoiler", dest="spoiler", action="store_true")
    spoiler.add_argument("--no-spoiler", dest="spoiler", action="store_false")
    edit.set_defaults(spoiler=None)

    status = commands.add_parser("status", help="Change goal status")
    status.add_argument("id")
    status.add_argument("status", choices=tuple(sorted(STATUSES)))

    delete = commands.add_parser("delete", help="Delete a goal")
    delete.add_argument("id")

    focus = commands.add_parser("focus", help="Suggest a next non-spoiler goal")
    commands.add_parser("stats", help="Show local progress and playtime")

    session = commands.add_parser("log-session", help="Record a play session locally")
    session.add_argument("--minutes", type=int, required=True)
    session.add_argument("--note", default="")
    session.add_argument("--spoiler", action="store_true")

    sessions = commands.add_parser("sessions", help="List recent sessions; spoiler notes hidden by default")
    sessions.add_argument("--show-spoilers", action="store_true")
    sessions.add_argument("--limit", type=int, default=20)

    export = commands.add_parser("export", help="Export a portable JSON backup")
    export.add_argument("destination", type=Path)
    restore = commands.add_parser("import-backup", help="Merge new IDs from a JSON backup (does not overwrite)")
    restore.add_argument("source", type=Path)
    return root


def main(argv: Sequence[str] | None = None) -> int:
    args = parser().parse_args(argv)
    journal = Journal(args.data_file)
    try:
        if args.command == "add":
            tags = [tag for tag in args.tags.split(",") if tag.strip()]
            entry = journal.add(args.title, args.category, args.region, args.note, args.spoiler, args.priority, tags)
            print(f"Added [{entry.id}] {entry.title} | priority {entry.priority}" + (" [SPOILER]" if entry.spoiler else ""))
        elif args.command == "list":
            entries = journal.list_entries(
                status=args.status, category=args.category, region=args.region, tag=args.tag,
                search=args.search, show_spoilers=args.show_spoilers, sort=args.sort,
            )
            for entry in entries:
                location = f" — {entry.region}" if entry.region else ""
                tags = " " + " ".join(f"#{tag}" for tag in entry.tags) if entry.tags else ""
                spoiler_mark = " [SPOILER]" if entry.spoiler else ""
                print(f"{STATUS_LABELS[entry.status]:12} P{entry.priority} [{entry.id}] {entry.title}{location} ({entry.category}){tags}{spoiler_mark}")
                if entry.note:
                    print(f"    {entry.note}")
            if not entries:
                print("No visible matching goals. Add one with: vice-notes add \"My goal\"")
            if not args.show_spoilers:
                hidden = sum(entry.spoiler for entry in journal.list_entries(show_spoilers=True, status=args.status, category=args.category, region=args.region, tag=args.tag, search=args.search, sort=args.sort))
                if hidden:
                    print(f"{hidden} spoiler goal(s) hidden; use --show-spoilers to reveal.")
        elif args.command == "edit":
            changes = {key: getattr(args, key) for key in ("title", "category", "region", "note", "spoiler", "priority") if getattr(args, key) is not None}
            if args.tags is not None:
                changes["tags"] = [tag for tag in args.tags.split(",") if tag.strip()]
            entry = journal.update_entry(args.id, **changes)
            print(f"Updated [{entry.id}] {entry.title}")
        elif args.command == "status":
            entry = journal.set_status(args.id, args.status)
            print(f"Status set to {STATUS_LABELS[entry.status]} for [{entry.id}] {entry.title}")
        elif args.command == "delete":
            entry = journal.remove(args.id)
            print(f"Deleted [{entry.id}] {entry.title}")
        elif args.command == "focus":
            entry = journal.focus()
            if entry is None:
                print("No open non-spoiler goals. Add one or reveal spoiler entries manually.")
            else:
                location = f" — {entry.region}" if entry.region else ""
                print(f"Next up: [{entry.id}] {entry.title}{location} | {STATUS_LABELS[entry.status]} | priority {entry.priority}")
                if entry.note:
                    print(entry.note)
        elif args.command == "stats":
            stats = journal.stats()
            hours, minutes = divmod(stats["minutes"], 60)
            print(
                f"Goals: {stats['total']} | Planned: {stats['planned']} | In progress: {stats['in_progress']} | Done: {stats['done']}\n"
                f"Sessions: {stats['sessions']} | Logged playtime: {hours}h {minutes}m | Spoiler goals: {stats['spoilers']}"
            )
        elif args.command == "log-session":
            session = journal.log_session(args.minutes, args.note, args.spoiler)
            print(f"Logged {session.minutes} minutes [{session.id}]" + (" [SPOILER NOTE]" if session.spoiler else ""))
        elif args.command == "sessions":
            sessions = journal.list_sessions(show_spoilers=args.show_spoilers, limit=args.limit)
            for session in sessions:
                marker = " [SPOILER]" if session.spoiler else ""
                print(f"{session.logged_at} | {session.minutes} min | [{session.id}]{marker}")
                if session.note:
                    print(f"    {session.note}")
            if not sessions:
                print("No visible play sessions yet.")
        elif args.command == "export":
            destination = journal.export(args.destination)
            print(f"Exported local journal to {destination}")
        elif args.command == "import-backup":
            added, skipped = journal.import_backup(args.source)
            print(f"Imported {added} new record(s); skipped {skipped} duplicate record(s). Existing records were not overwritten.")
        return 0
    except JournalError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
