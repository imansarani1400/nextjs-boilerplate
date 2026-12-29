from __future__ import annotations

import json
import os
import tempfile
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 2
STATUSES = {"planned", "in-progress", "done"}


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
    status: str
    priority: int
    tags: list[str]
    created_at: str
    updated_at: str


@dataclass(frozen=True)
class PlaySession:
    id: str
    logged_at: str
    minutes: int
    note: str
    spoiler: bool


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _decode_document(raw: Any) -> tuple[list[Entry], list[PlaySession]]:
    if not isinstance(raw, dict):
        raise JournalError("Invalid journal format; expected a JSON object.")
    version = raw.get("schema_version")
    if version not in {1, SCHEMA_VERSION}:
        raise JournalError("Unsupported journal version; keep a backup before editing this file.")
    raw_entries = raw.get("entries")
    raw_sessions = raw.get("sessions", []) if version == SCHEMA_VERSION else []
    if not isinstance(raw_entries, list) or not isinstance(raw_sessions, list):
        raise JournalError("Invalid journal format; entries and sessions must be lists.")

    entries: list[Entry] = []
    try:
        for item in raw_entries:
            if not isinstance(item, dict):
                raise JournalError("Invalid entry record.")
            if version == 1:
                legacy = dict(item)
                created = legacy.pop("created_at")
                was_done = legacy.pop("done", False)
                if not isinstance(was_done, bool):
                    raise JournalError("Invalid legacy completion flag.")
                item = {
                    **legacy,
                    "status": "done" if was_done else "planned",
                    "priority": 2,
                    "tags": [],
                    "created_at": created,
                    "updated_at": created,
                }
            entry = Entry(**item)
            for field_name in ("id", "category", "region", "note", "created_at", "updated_at"):
                if not isinstance(getattr(entry, field_name), str):
                    raise JournalError(f"Invalid {field_name} for entry.")
            if not entry.id:
                raise JournalError("Entry ID cannot be empty.")
            if not isinstance(entry.title, str) or not entry.title.strip():
                raise JournalError("Entry title must be a non-empty string.")
            if not isinstance(entry.status, str) or entry.status not in STATUSES:
                raise JournalError(f"Invalid status for entry {entry.id}.")
            if not isinstance(entry.priority, int) or isinstance(entry.priority, bool) or entry.priority not in {1, 2, 3}:
                raise JournalError(f"Invalid priority for entry {entry.id}; use 1, 2, or 3.")
            if (not isinstance(entry.tags, list) or len(entry.tags) > 20
                    or any(not isinstance(tag, str) or len(tag) > 40 for tag in entry.tags)):
                raise JournalError(f"Invalid tags for entry {entry.id}.")
            if not isinstance(entry.spoiler, bool):
                raise JournalError(f"Invalid spoiler flag for entry {entry.id}.")
            entries.append(entry)
        sessions: list[PlaySession] = []
        for item in raw_sessions:
            if not isinstance(item, dict):
                raise JournalError("Invalid play-session record.")
            session = PlaySession(**item)
            if not isinstance(session.id, str) or not session.id or not isinstance(session.logged_at, str):
                raise JournalError("Invalid ID or timestamp for play session.")
            if not isinstance(session.minutes, int) or isinstance(session.minutes, bool) or not 1 <= session.minutes <= 1440:
                raise JournalError(f"Invalid duration for play session {session.id}.")
            if not isinstance(session.note, str) or not isinstance(session.spoiler, bool):
                raise JournalError(f"Invalid fields for play session {session.id}.")
            sessions.append(session)
        if len({entry.id for entry in entries}) != len(entries):
            raise JournalError("Journal contains duplicate entry IDs.")
        if len({session.id for session in sessions}) != len(sessions):
            raise JournalError("Journal contains duplicate play-session IDs.")
    except (TypeError, KeyError) as exc:
        raise JournalError(f"Invalid record in journal: {exc}") from exc
    return entries, sessions


class Journal:
    def __init__(self, path: Path):
        self.path = Path(path).expanduser()

    def _load(self) -> tuple[list[Entry], list[PlaySession]]:
        if not self.path.exists():
            return [], []
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise JournalError(f"Cannot read journal: {exc}") from exc
        return _decode_document(raw)

    def _write(self, entries: list[Entry], sessions: list[PlaySession]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._atomic_json(self.path, {
            "schema_version": SCHEMA_VERSION,
            "entries": [asdict(entry) for entry in entries],
            "sessions": [asdict(session) for session in sessions],
        })

    @staticmethod
    def _atomic_json(destination: Path, payload: dict[str, Any]) -> None:
        fd, temp_name = tempfile.mkstemp(prefix=f".{destination.name}.", dir=destination.parent)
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
            os.replace(temp_name, destination)
            try:
                os.chmod(destination, 0o600)
            except OSError:
                pass
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)

    def list_entries(
        self,
        *,
        status: str | None = None,
        category: str | None = None,
        region: str | None = None,
        tag: str | None = None,
        search: str | None = None,
        show_spoilers: bool = False,
        sort: str = "priority",
    ) -> list[Entry]:
        entries, _ = self._load()
        if status and status not in STATUSES:
            raise JournalError(f"Invalid status: {status}")
        query = (search or "").casefold()
        filtered = [
            entry for entry in entries
            if (show_spoilers or not entry.spoiler)
            and (status is None or entry.status == status)
            and (category is None or entry.category.casefold() == category.casefold())
            and (region is None or region.casefold() in entry.region.casefold())
            and (tag is None or tag.casefold() in {value.casefold() for value in entry.tags})
            and (not query or query in " ".join((entry.title, entry.category, entry.region, entry.note, *entry.tags)).casefold())
        ]
        if sort == "priority":
            filtered.sort(key=lambda entry: (entry.status == "done", entry.priority, entry.created_at))
        elif sort == "recent":
            filtered.sort(key=lambda entry: entry.updated_at, reverse=True)
        else:
            raise JournalError(f"Invalid sort order: {sort}")
        return filtered

    def add(
        self,
        title: str,
        category: str = "custom",
        region: str = "",
        note: str = "",
        spoiler: bool = False,
        priority: int = 2,
        tags: list[str] | None = None,
    ) -> Entry:
        title = title.strip()
        if not title:
            raise JournalError("Title cannot be empty.")
        if priority not in {1, 2, 3}:
            raise JournalError("Priority must be 1 (high), 2 (normal), or 3 (low).")
        entries, sessions = self._load()
        stamp = _now()
        entry = Entry(
            id=uuid.uuid4().hex[:8],
            title=title,
            category=category.strip() or "custom",
            region=region.strip(),
            note=note.strip(),
            spoiler=bool(spoiler),
            status="planned",
            priority=priority,
            tags=_clean_tags(tags or []),
            created_at=stamp,
            updated_at=stamp,
        )
        entries.append(entry)
        self._write(entries, sessions)
        return entry

    def update_entry(self, entry_id: str, **changes: Any) -> Entry:
        allowed = {"title", "category", "region", "note", "spoiler", "status", "priority", "tags"}
        changes = {key: value for key, value in changes.items() if value is not None}
        if not changes or set(changes) - allowed:
            raise JournalError("Provide at least one supported field to update.")
        if "title" in changes:
            changes["title"] = changes["title"].strip()
            if not changes["title"]:
                raise JournalError("Title cannot be empty.")
        if "priority" in changes and changes["priority"] not in {1, 2, 3}:
            raise JournalError("Priority must be 1, 2, or 3.")
        if "status" in changes and changes["status"] not in STATUSES:
            raise JournalError(f"Status must be one of: {', '.join(sorted(STATUSES))}.")
        if "tags" in changes:
            changes["tags"] = _clean_tags(changes["tags"])
        if "category" in changes:
            changes["category"] = changes["category"].strip() or "custom"
        for key in ("region", "note"):
            if key in changes:
                changes[key] = changes[key].strip()
        changes["updated_at"] = _now()
        entries, sessions = self._load()
        for index, entry in enumerate(entries):
            if entry.id == entry_id:
                updated = Entry(**{**asdict(entry), **changes})
                entries[index] = updated
                self._write(entries, sessions)
                return updated
        raise JournalError(f"No entry found with ID {entry_id}.")

    def set_status(self, entry_id: str, status: str) -> Entry:
        if status not in STATUSES:
            raise JournalError(f"Status must be one of: {', '.join(sorted(STATUSES))}.")
        return self.update_entry(entry_id, status=status)

    def mark_done(self, entry_id: str) -> Entry:
        # Keep the original command/API compatible with v1 users.
        entries, _ = self._load()
        for entry in entries:
            if entry.id == entry_id:
                return self._update_status(entry_id, "done")
        raise JournalError(f"No entry found with ID {entry_id}.")

    def _update_status(self, entry_id: str, status: str) -> Entry:
        entries, sessions = self._load()
        for index, entry in enumerate(entries):
            if entry.id == entry_id:
                updated = Entry(**{**asdict(entry), "status": status, "updated_at": _now()})
                entries[index] = updated
                self._write(entries, sessions)
                return updated
        raise JournalError(f"No entry found with ID {entry_id}.")

    def remove(self, entry_id: str) -> Entry:
        entries, sessions = self._load()
        for index, entry in enumerate(entries):
            if entry.id == entry_id:
                removed = entries.pop(index)
                self._write(entries, sessions)
                return removed
        raise JournalError(f"No entry found with ID {entry_id}.")

    def focus(self) -> Entry | None:
        open_entries = [entry for entry in self._load()[0] if entry.status != "done" and not entry.spoiler]
        if not open_entries:
            return None
        open_entries.sort(key=lambda entry: (entry.status != "in-progress", entry.priority, entry.created_at))
        return open_entries[0]

    def log_session(self, minutes: int, note: str = "", spoiler: bool = False) -> PlaySession:
        if not isinstance(minutes, int) or isinstance(minutes, bool) or not 1 <= minutes <= 1440:
            raise JournalError("Session duration must be between 1 and 1440 minutes.")
        entries, sessions = self._load()
        session = PlaySession(uuid.uuid4().hex[:8], _now(), minutes, note.strip(), bool(spoiler))
        sessions.append(session)
        self._write(entries, sessions)
        return session

    def list_sessions(self, *, show_spoilers: bool = False, limit: int = 20) -> list[PlaySession]:
        if limit < 1:
            raise JournalError("Session limit must be at least 1.")
        sessions = self._load()[1]
        visible = [session for session in sessions if show_spoilers or not session.spoiler]
        return list(reversed(visible[-limit:]))

    def export(self, destination: Path) -> Path:
        destination = Path(destination).expanduser()
        destination.parent.mkdir(parents=True, exist_ok=True)
        entries, sessions = self._load()
        self._atomic_json(destination, {
            "schema_version": SCHEMA_VERSION,
            "entries": [asdict(entry) for entry in entries],
            "sessions": [asdict(session) for session in sessions],
        })
        return destination

    def import_backup(self, source: Path) -> tuple[int, int]:
        source = Path(source).expanduser()
        try:
            raw = json.loads(source.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise JournalError(f"Cannot read backup: {exc}") from exc
        incoming_entries, incoming_sessions = _decode_document(raw)
        entries, sessions = self._load()
        entry_ids = {entry.id for entry in entries}
        session_ids = {session.id for session in sessions}
        new_entries = [entry for entry in incoming_entries if entry.id not in entry_ids]
        new_sessions = [session for session in incoming_sessions if session.id not in session_ids]
        if new_entries or new_sessions:
            self._write(entries + new_entries, sessions + new_sessions)
        return len(new_entries) + len(new_sessions), (len(incoming_entries) + len(incoming_sessions)) - len(new_entries) - len(new_sessions)

    def stats(self) -> dict[str, int]:
        entries, sessions = self._load()
        return {
            "total": len(entries),
            "planned": sum(entry.status == "planned" for entry in entries),
            "in_progress": sum(entry.status == "in-progress" for entry in entries),
            "done": sum(entry.status == "done" for entry in entries),
            "spoilers": sum(entry.spoiler for entry in entries),
            "sessions": len(sessions),
            "minutes": sum(session.minutes for session in sessions),
        }


def _clean_tags(tags: list[str]) -> list[str]:
    if not isinstance(tags, list) or any(not isinstance(tag, str) for tag in tags):
        raise JournalError("Tags must be a list of text values.")
    cleaned = list(dict.fromkeys(tag.strip().lstrip("#") for tag in tags if tag.strip().lstrip("#")))
    if len(cleaned) > 20 or any(len(tag) > 40 for tag in cleaned):
        raise JournalError("Use at most 20 tags, each no longer than 40 characters.")
    return cleaned
