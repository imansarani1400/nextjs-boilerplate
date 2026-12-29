from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .journal import Journal, JournalError

DEFAULT_PATH = Path.home() / ".vice-city-fieldnotes.json"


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
    add.add_argument("--spoiler", action="store_true", help="Hide this entry from the default list")

    listing = commands.add_parser("list", help="List entries; spoiler entries are hidden by default")
    listing.add_argument("--show-spoilers", action="store_true", help="Include spoiler-tagged entries")

    done = commands.add_parser("done", help="Mark an entry complete")
    done.add_argument("id")

    delete = commands.add_parser("delete", help="Delete an entry")
    delete.add_argument("id")

    commands.add_parser("stats", help="Show local progress counts")
    export = commands.add_parser("export", help="Export a portable JSON copy")
    export.add_argument("destination", type=Path)
    return root


def main(argv: Sequence[str] | None = None) -> int:
    args = parser().parse_args(argv)
    journal = Journal(args.data_file)
    try:
        if args.command == "add":
            entry = journal.add(args.title, args.category, args.region, args.note, args.spoiler)
            print(f"Added [{entry.id}] {entry.title}" + (" [SPOILER]" if entry.spoiler else ""))
        elif args.command == "list":
            entries = journal.list_entries()
            visible = [entry for entry in entries if args.show_spoilers or not entry.spoiler]
            for entry in visible:
                status = "✓" if entry.done else "○"
                spoiler = " [SPOILER]" if entry.spoiler else ""
                location = f" — {entry.region}" if entry.region else ""
                print(f"{status} [{entry.id}] {entry.title}{location} ({entry.category}){spoiler}")
                if entry.note:
                    print(f"    {entry.note}")
            hidden = len(entries) - len(visible)
            if hidden:
                print(f"{hidden} spoiler entr{'y' if hidden == 1 else 'ies'} hidden; use --show-spoilers to reveal.")
            if not entries:
                print("No notes yet. Add one with: vice-notes add \"My goal\"")
        elif args.command == "done":
            entry = journal.mark_done(args.id)
            print(f"Completed [{entry.id}] {entry.title}")
        elif args.command == "delete":
            entry = journal.remove(args.id)
            print(f"Deleted [{entry.id}] {entry.title}")
        elif args.command == "stats":
            stats = journal.stats()
            print(f"Total: {stats['total']} | Open: {stats['open']} | Done: {stats['done']} | Spoiler-tagged: {stats['spoilers']}")
        elif args.command == "export":
            destination = journal.export(args.destination)
            print(f"Exported local journal to {destination}")
        return 0
    except JournalError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
