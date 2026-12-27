"""Offline tests — batch 14 (Trilium #193, QOwnNotes #209)."""
from __future__ import annotations

import unittest

from brain import qownnotes_integration as qon
from brain import trilium_integration as trilium

NOTE = """---
tags: [#project]
---

# My Project

Some **text** with #work and #idea tags.

- [ ] open task
- [x] done task
"""
NOTE2 = """# Second note

More content about #work and #home.
"""


class TriliumTests(unittest.TestCase):
    def test_payload(self) -> None:
        out = trilium.note_payload("root", "New note", "hello", "text")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["payload"]["parentNoteId"], "root")
        self.assertEqual(out["payload"]["type"], "text")
        self.assertEqual(out["endpoint"], "/etapi/create-note")
        self.assertFalse(trilium.note_payload("", "t")["ok"])
        self.assertFalse(trilium.note_payload("root", "")["ok"])
        self.assertFalse(trilium.note_payload("root", "t", kind="bogus")["ok"])

    def test_normalize(self) -> None:
        rec = trilium.normalize_note({"noteId": "abc", "title": "T", "type": "text",
                                      "isProtected": True, "content": "hello",
                                      "attributes": [{"type": "label", "name": "tag1"}]})
        self.assertEqual(rec["note_id"], "abc")
        self.assertTrue(rec["is_protected"])
        self.assertEqual(rec["labels"], ["tag1"])
        self.assertEqual(rec["content_chars"], 5)
        self.assertFalse(trilium.tool_note("bad")["ok"])


class QOwnNotesTests(unittest.TestCase):
    def test_parse_note(self) -> None:
        out = qon.parse_note(NOTE, name="project.md")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["title"], "My Project")
        self.assertEqual(out["tags"], ["idea", "project", "work"])
        self.assertEqual(out["todo_open"], 1)
        self.assertEqual(len(out["todos"]), 2)
        self.assertGreater(out["words"], 5)

    def test_no_frontmatter(self) -> None:
        out = qon.parse_note(NOTE2)
        self.assertEqual(out["tags"], ["home", "work"])
        self.assertEqual(out["frontmatter"], {})

    def test_vault(self) -> None:
        notes = [qon.parse_note(NOTE), qon.parse_note(NOTE2)]
        out = qon.vault_summary(notes)
        self.assertEqual(out["notes"], 2)
        self.assertEqual(out["tag_cloud"][0], {"tag": "work", "count": 2})
        self.assertEqual(out["todos_open"], 1)
        self.assertEqual(out["todos_done"], 1)
        self.assertFalse(qon.vault_summary("nope")["ok"])

    def test_errors(self) -> None:
        self.assertFalse(qon.parse_note(None)["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(trilium.info()["license"], "AGPL-3.0")
        self.assertEqual(qon.info()["license"], "GPL-2.0")


if __name__ == "__main__":
    unittest.main()
