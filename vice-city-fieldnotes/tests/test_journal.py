import json
import tempfile
import unittest
from pathlib import Path

from vice_city_fieldnotes.journal import Journal, JournalError


class JournalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.path = self.root / "nested" / "journal.json"
        self.journal = Journal(self.path)

    def tearDown(self):
        self.temp.cleanup()

    def test_add_filter_update_and_status(self):
        entry = self.journal.add("Explore coast", category="exploration", note="Personal note", priority=1, tags=["beach", "route"])
        self.assertEqual(self.journal.list_entries(tag="beach"), [entry])
        updated = self.journal.update_entry(entry.id, title="Coastal sweep", tags=["shore"], region="Leonida")
        self.assertEqual(updated.title, "Coastal sweep")
        self.assertEqual(updated.tags, ["shore"])
        self.assertEqual(self.journal.list_entries(search="coastal", status="planned"), [updated])
        active = self.journal.set_status(entry.id, "in-progress")
        self.assertEqual(active.status, "in-progress")
        done = self.journal.mark_done(entry.id)
        self.assertEqual(done.status, "done")

    def test_spoilers_hidden_by_default(self):
        safe = self.journal.add("Safe goal")
        hidden = self.journal.add("Story detail", spoiler=True)
        self.assertEqual(len(self.journal.list_entries()), 1)
        self.assertIn(hidden, self.journal.list_entries(show_spoilers=True))
        self.assertEqual(self.journal.focus(), safe)
        self.journal.set_status(safe.id, "done")
        self.assertIsNone(self.journal.focus())

    def test_focus_prefers_in_progress_then_high_priority(self):
        low = self.journal.add("Low", priority=3)
        high = self.journal.add("High", priority=1)
        active = self.journal.set_status(low.id, "in-progress")
        self.assertEqual(self.journal.focus(), active)
        self.journal.set_status(active.id, "planned")
        self.assertEqual(self.journal.focus(), high)

    def test_play_sessions_and_stats(self):
        self.journal.add("Goal", spoiler=True)
        self.journal.log_session(75, "Played the coast", spoiler=True)
        self.journal.log_session(45)
        self.assertEqual(len(self.journal.list_sessions()), 1)
        self.assertEqual(len(self.journal.list_sessions(show_spoilers=True)), 2)
        self.assertEqual(self.journal.stats()["minutes"], 120)
        self.assertEqual(self.journal.stats()["sessions"], 2)

    def test_invalid_session_duration_is_rejected(self):
        for minutes in (0, 1441, True):
            with self.subTest(minutes=minutes), self.assertRaises(JournalError):
                self.journal.log_session(minutes)

    def test_export_and_import_merge_without_overwrite(self):
        original = self.journal.add("Original", note="keep me")
        self.journal.log_session(30)
        backup = self.root / "backup.json"
        self.journal.export(backup)
        other = Journal(self.root / "other.json")
        other.add("From backup")
        incoming = self.root / "incoming.json"
        other.export(incoming)
        added, skipped = self.journal.import_backup(backup)
        self.assertEqual((added, skipped), (0, 2))
        added, skipped = self.journal.import_backup(incoming)
        self.assertEqual((added, skipped), (1, 0))
        self.assertEqual(next(item for item in self.journal.list_entries(show_spoilers=True) if item.id == original.id).note, "keep me")

    def test_schema_v1_migrates_when_read_and_upgrades_on_write(self):
        self.path.parent.mkdir(parents=True)
        legacy = {
            "schema_version": 1,
            "entries": [{"id": "old12345", "title": "Legacy", "category": "custom", "region": "", "note": "", "spoiler": False, "done": True, "created_at": "2026-01-01T00:00:00+00:00"}],
        }
        self.path.write_text(json.dumps(legacy), encoding="utf-8")
        item = self.journal.list_entries(show_spoilers=True)[0]
        self.assertEqual(item.status, "done")
        self.journal.log_session(10)
        upgraded = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(upgraded["schema_version"], 2)
        self.assertEqual(upgraded["entries"][0]["status"], "done")

    def test_invalid_file_is_not_silently_overwritten(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_text("not-json", encoding="utf-8")
        with self.assertRaises(JournalError):
            self.journal.add("Should not overwrite")
        self.assertEqual(self.path.read_text(encoding="utf-8"), "not-json")

    def test_bad_backup_does_not_overwrite_journal(self):
        existing = self.journal.add("Keep")
        bad = self.root / "bad.json"
        bad.write_text("{}", encoding="utf-8")
        with self.assertRaises(JournalError):
            self.journal.import_backup(bad)
        self.assertEqual(self.journal.list_entries(), [existing])

    def test_empty_title_and_bad_priority_are_rejected(self):
        with self.assertRaises(JournalError):
            self.journal.add("  ")
        with self.assertRaises(JournalError):
            self.journal.add("Goal", priority=7)


if __name__ == "__main__":
    unittest.main()
