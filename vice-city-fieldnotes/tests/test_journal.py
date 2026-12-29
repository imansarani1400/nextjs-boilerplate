import json
import tempfile
import unittest
from pathlib import Path

from vice_city_fieldnotes.journal import Journal, JournalError


class JournalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "nested" / "journal.json"
        self.journal = Journal(self.path)

    def tearDown(self):
        self.temp.cleanup()

    def test_add_and_read_entry(self):
        entry = self.journal.add("Explore the coast", category="exploration", note="My own note")
        self.assertEqual(self.journal.list_entries(), [entry])
        self.assertTrue(self.path.exists())
        self.assertTrue(entry.id)

    def test_spoiler_flag_is_persisted(self):
        entry = self.journal.add("Story note", spoiler=True)
        self.assertTrue(self.journal.list_entries()[0].spoiler)
        self.assertEqual(entry.id, self.journal.list_entries()[0].id)

    def test_mark_done_and_stats(self):
        entry = self.journal.add("A goal")
        updated = self.journal.mark_done(entry.id)
        self.assertTrue(updated.done)
        self.assertEqual(self.journal.stats(), {"total": 1, "done": 1, "open": 0, "spoilers": 0})

    def test_remove_entry(self):
        entry = self.journal.add("Temporary")
        self.assertEqual(self.journal.remove(entry.id), entry)
        self.assertEqual(self.journal.list_entries(), [])

    def test_missing_entry_returns_friendly_error(self):
        with self.assertRaises(JournalError):
            self.journal.mark_done("missing")

    def test_export_is_portable_json(self):
        self.journal.add("Spoiler", spoiler=True)
        destination = Path(self.temp.name) / "backup.json"
        self.journal.export(destination)
        payload = json.loads(destination.read_text(encoding="utf-8"))
        self.assertEqual(payload["schema_version"], 1)
        self.assertTrue(payload["entries"][0]["spoiler"])

    def test_invalid_file_is_not_silently_overwritten(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_text("not-json", encoding="utf-8")
        with self.assertRaises(JournalError):
            self.journal.add("Should not overwrite")
        self.assertEqual(self.path.read_text(encoding="utf-8"), "not-json")

    def test_empty_title_is_rejected(self):
        with self.assertRaises(JournalError):
            self.journal.add("  ")


if __name__ == "__main__":
    unittest.main()
