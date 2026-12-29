from __future__ import annotations

import json
import os
import tempfile
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1


class JournalError(Exception):
    """Expected, user-facing journal error."""


@dataclass(frozen=True)
class Entry:
    id: str
    title: str
    category: str
    region: str
    note: str
    spoiler: bool
    done: bool
    created_at: str


class Journal:
    def __init__(self, path: Path):
        self.path = Path(path).expanduser()

    def _read(self) -> list[Entry]:
        if not self.path.exists():
            return []
        try:
            raw: Any = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise JournalError(f"Cannot read journal: {exc}") from exc
        if not isinstance(raw, dict) or raw.get("schema_version") != SCHEMA_VERSION or not isinstance(raw.get("entries"), list):
            raise JournalError("Unsupported or invalid journal format; keep a backup before editing this file.")
        try:
            return [Entry(**item) for item in raw["entries"]]
        except (TypeError, KeyError) as exc:
            raise JournalError(f"Invalid entry in journal: {exc}") from exc

    def _write(self, entries: list[Entry]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "schema_version": SCHEMA_VERSION,
            "entries": [asdict(entry) for entry in entries],
        }
        fd, temp_name = tempfile.mkstemp(prefix=f".{self.path.name}.", dir=self.path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, ensure_ascii=False, indent=2)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            try:
                os.chmod(temp_name, 0o600)
            except OSError:
                pass
            os.replace(temp_name, self.path)
            try:
                os.chmod(self.path, 0o600)
            except OSError:
                pass
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)

    def list_entries(self) -> list[Entry]:
        return self._read()

    def add(self, title: str, category: str = "custom", region: str = "", note: str = "", spoiler: bool = False) -> Entry:
        title = title.strip()
        if not title:
            raise JournalError("Title cannot be empty.")
        entries = self._read()
        entry = Entry(
            id=uuid.uuid4().hex[:8],
            title=title,
            category=category.strip() or "custom",
            region=region.strip(),
            note=note.strip(),
            spoiler=bool(spoiler),
            done=False,
            created_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        )
        entries.append(entry)
        self._write(entries)
        return entry

    def mark_done(self, entry_id: str) -> Entry:
        return self._update(entry_id, done=True)

    def remove(self, entry_id: str) -> Entry:
        entries = self._read()
        for index, entry in enumerate(entries):
            if entry.id == entry_id:
                removed = entries.pop(index)
                self._write(entries)
                return removed
        raise JournalError(f"No entry found with ID {entry_id}.")

    def _update(self, entry_id: str, **changes: Any) -> Entry:
        entries = self._read()
        for index, entry in enumerate(entries):
            if entry.id == entry_id:
                updated = Entry(**{**asdict(entry), **changes})
                entries[index] = updated
                self._write(entries)
                return updated
        raise JournalError(f"No entry found with ID {entry_id}.")

    def export(self, destination: Path) -> Path:
        destination = Path(destination).expanduser()
        destination.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "schema_version": SCHEMA_VERSION,
            "entries": [asdict(entry) for entry in self._read()],
        }
        destination.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        try:
            os.chmod(destination, 0o600)
        except OSError:
            pass
        return destination

    def stats(self) -> dict[str, int]:
        entries = self._read()
        return {
            "total": len(entries),
            "done": sum(entry.done for entry in entries),
            "open": sum(not entry.done for entry in entries),
            "spoilers": sum(entry.spoiler for entry in entries),
        }
