# -*- coding: utf-8 -*-
"""Batch-14 local layer (repos #8-#15) — functional offline tests.

Ye tests asli kaam karte hain: temp files banate hain, parser chalate hain, aur
output verify karte hain. Koi network nahi, koi external app nahi (CLI adapters
ke liye sirf "binary na ho to honest error" behaviour test hota hai).
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import repo14_008_super_productivity as sp  # noqa: E402
from brain import repo14_009_stretchly as stretchly  # noqa: E402
from brain import repo14_010_workrave as workrave  # noqa: E402
from brain import repo14_011_safeeyes as safeeyes  # noqa: E402
from brain import repo14_012_taskwarrior as taskwarrior  # noqa: E402
from brain import repo14_013_timewarrior as timewarrior  # noqa: E402
from brain import repo14_015_todo_txt_cli as todo  # noqa: E402
from brain import repo14_services as services  # noqa: E402
from brain import repo_local_engine as le  # noqa: E402
from brain import todo_txt  # noqa: E402


class EngineSafetyTests(unittest.TestCase):
    def test_system_paths_are_refused(self):
        for bad in ("C:\\Windows\\System32\\drivers\\etc\\hosts",
                    "C:\\Program Files\\x", "C:\\"):
            self.assertFalse(le.check_path(bad)["ok"], bad)

    def test_home_paths_are_allowed(self):
        self.assertTrue(le.check_path(os.path.expanduser("~/okitas_probe.txt"))["ok"])

    def test_invalid_json_is_an_honest_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "bad.json")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("{not json")
            got = le.read_json(path)
            self.assertFalse(got["ok"])
            self.assertIn("invalid JSON", got["error"])

    def test_dry_run_never_executes(self):
        out = le.dry_run(taskwarrior.SERVICE, "export")
        self.assertTrue(out["ok"], out)
        self.assertFalse(out["write"])
        self.assertEqual(out["argv"], ["task", "export"])

    def test_unknown_action_lists_actions(self):
        out = le.dry_run(stretchly.SERVICE, "nope")
        self.assertFalse(out["ok"])
        self.assertIn("set_interval", out["actions"])


class TodoTxtFormatTests(unittest.TestCase):
    def test_parse_full_line(self):
        # spec order: x [priority] [completion-date] [creation-date] text
        row = todo_txt.parse_line(
            "x (B) 2026-12-05 2026-12-01 Buy milk +groceries @shop due:2026-12-06")
        self.assertTrue(row["done"])
        self.assertEqual(row["completed"], "2026-12-05")
        self.assertEqual(row["priority"], "B")
        self.assertEqual(row["created"], "2026-12-01")
        self.assertEqual(row["text"], "Buy milk +groceries @shop due:2026-12-06")
        self.assertEqual(row["projects"], ["groceries"])
        self.assertEqual(row["contexts"], ["shop"])
        self.assertEqual(row["due"], "2026-12-06")

    def test_parse_open_line_without_priority(self):
        row = todo_txt.parse_line("2026-12-09 Call Ali +work")
        self.assertFalse(row["done"])
        self.assertIsNone(row["priority"])
        self.assertEqual(row["projects"], ["work"])

    def test_summary_buckets(self):
        rows = todo_txt.parse_text(
            "2026-12-01 Overdue +work due:2026-12-05\n"
            "2026-12-01 Today @home due:2026-12-10\n"
            "2026-12-01 Soon due:2026-12-13\n"
            "x 2026-12-01 Done task\n")
        out = todo_txt.summarize(rows, today="2026-12-10")
        self.assertEqual(out["total"], 4)
        self.assertEqual(out["done"], 1)
        self.assertEqual(out["open"], 3)
        self.assertEqual(out["overdue"], 1)
        self.assertEqual(out["due_today"], 1)
        self.assertEqual(out["due_next_7_days"], 1)
        self.assertEqual(out["projects"], {"work": 1})

    def test_build_line_order(self):
        line = todo_txt.build_line("Ship it", priority="a", project="empire",
                                   context="dev", due="2026-12-31",
                                   created="2026-12-10")
        self.assertEqual(line, "(A) 2026-12-10 Ship it +empire @dev due:2026-12-31")
        self.assertEqual(todo_txt.parse_line(line)["priority"], "A")


class TodoTxtAdapterTests(unittest.TestCase):
    def _make(self, tmp, body):
        path = os.path.join(tmp, "todo.txt")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(body)
        return path

    def test_read_and_add_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._make(tmp, "2026-12-01 Old task +work due:2026-12-05\n")
            got = todo.call("read", approved=True, path=path, today="2026-12-10")
            self.assertTrue(got["ok"], got)
            self.assertEqual(got["summary"]["open"], 1)
            self.assertEqual(got["summary"]["overdue"], 1)
            added = todo.call("add", approved=True, path=path, text="New task",
                              priority="B", project="empire", due="2026-12-20")
            self.assertTrue(added["ok"], added)
            self.assertIn("New task +empire due:2026-12-20", added["line"])
            again = todo.call("read", approved=True, path=path, today="2026-12-10")
            self.assertEqual(again["summary"]["open"], 2)

    def test_missing_file_is_reported_honestly(self):
        got = todo.call("read", approved=True, path="~/definitely-not-here-12345.txt")
        self.assertFalse(got["ok"])
        self.assertIn("not_found", got.get("reason", "") + got.get("error", ""))


class StretchlyTests(unittest.TestCase):
    def _cfg(self, tmp):
        path = os.path.join(tmp, "config.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"microbreakInterval": 10, "breakInterval": 30,
                       "microbreakDuration": 20, "breakDuration": 300,
                       "postpone": True}, fh)
        return path

    def test_read_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            got = stretchly.call("read_config", approved=True, path=self._cfg(tmp))
            self.assertTrue(got["ok"], got)
            self.assertEqual(got["microbreak_minutes"], 10)
            self.assertEqual(got["break_minutes"], 30)

    def test_plan_breaks_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            got = stretchly.call("plan_breaks", approved=True,
                                 path=self._cfg(tmp), count=3)
            self.assertTrue(got["ok"], got)
            self.assertEqual(len(got["breaks"]), 3)
            self.assertEqual(got["breaks"][0]["after_minutes"], 10)

    def test_set_interval_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._cfg(tmp)
            got = stretchly.call("set_interval", approved=True, path=path,
                                 microbreak_minutes=5)
            self.assertTrue(got["ok"], got)
            with open(path, encoding="utf-8") as fh:
                written = json.load(fh)
            self.assertEqual(written["microbreakInterval"], 5)


class WorkraveAndSafeEyesTests(unittest.TestCase):
    def test_workrave_ini(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "workrave.ini")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("[timers]\nmicro_pause/limit=300\n"
                         "rest_break/limit=1800\nmicro_pause/enabled=true\n")
            got = workrave.call("read_config", approved=True, path=path)
            self.assertTrue(got["ok"], got)
            self.assertIn("timers", got["sections"])
            plan = workrave.call("plan", approved=True, path=path)
            self.assertTrue(plan["ok"], plan)
            self.assertEqual(plan["timers"][0]["limit_minutes"], 5.0)
            self.assertEqual(plan["timers"][1]["limit_minutes"], 30.0)

    def test_safeeyes_breaks(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "safeeyes.json")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump({"breaks": [
                    {"name": "Short break", "time": 15, "interval": 10,
                     "enabled": True},
                    {"name": "Long break", "time": 60, "interval": 30,
                     "enabled": False},
                ]}, fh)
            got = safeeyes.call("read_config", approved=True, path=path)
            self.assertTrue(got["ok"], got)
            self.assertEqual(got["break_count"], 2)
            plan = safeeyes.call("plan", approved=True, path=path, count=2)
            self.assertEqual(plan["active_breaks"], 1)
            self.assertEqual(plan["schedule"][0]["after_minutes"], 10)


class SuperProductivityTests(unittest.TestCase):
    def test_read_export(self):
        tasks = {
            "1": {"id": "1", "isDone": False,
                  "timeSpentOnDay": {"2026-12-09": 600000}},
            "2": {"id": "2", "isDone": True,
                  "timeSpentOnDay": {"2026-12-09": 1200000}},
        }
        payload = {
            "version": 2,
            "data": {
                "task": {"ids": ["1", "2"], "entities": tasks},
                "project": {"entities": {"p1": {"id": "p1"}}},
                "tag": {"entities": {}},
            },
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sp-export.json")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(payload, fh)
            got = sp.call("read_export", approved=True, path=path)
            self.assertTrue(got["ok"], got)
            self.assertEqual(got["tasks"], 2)
            self.assertEqual(got["done"], 1)
            self.assertEqual(got["open"], 1)
            self.assertEqual(got["projects"], 1)
            self.assertEqual(got["time_spent_minutes"], 30.0)

    def test_missing_export_is_honest(self):
        got = sp.call("read_export", approved=True)
        self.assertFalse(got["ok"])
        self.assertIn("path required", got["error"])


class CliAdapterTests(unittest.TestCase):
    def test_probe_reports_binary_and_data(self):
        for mod in (taskwarrior, timewarrior):
            got = mod.call("probe", approved=True)
            self.assertIn("binary", got)
            self.assertIn("candidates", got)

    def test_missing_binary_is_reported(self):
        for mod, binary, action in ((taskwarrior, "task", "export"),
                                    (timewarrior, "timew", "export")):
            if le.which(binary):
                continue        # installed machine: live path covered elsewhere
            got = mod.call(action, approved=True)
            self.assertFalse(got["ok"])
            self.assertIn("not found", json.dumps(got).lower())


class SleekAndWatsonTests(unittest.TestCase):
    def test_sleek_uses_the_shared_todo_parser(self):
        from brain import repo14_016_sleek as sleek
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "todos.txt")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("2026-12-01 Sleek task +ui due:2026-12-05\n")
            got = sleek.call("read", approved=True, path=path, today="2026-12-10")
            self.assertTrue(got["ok"], got)
            self.assertEqual(got["summary"]["open"], 1)
            self.assertEqual(got["summary"]["overdue"], 1)
            added = sleek.call("add", approved=True, path=path, text="From Sleek",
                               priority="C")
            self.assertTrue(added["ok"], added)
            self.assertTrue(added["line"].startswith("(C) "))
        # dono adapters ek hi parser use karte hain (duplicate code nahi)
        self.assertIs(sleek.todo_txt.parse_text, todo_txt.parse_text)

    def test_watson_frames_math(self):
        from brain import repo14_017_watson as watson
        frames = {"empire": [[100.0, 160.0], [200.0, 260.0]],
                  "docs": [[0.0, 30.0]]}
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "frames")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(frames, fh)
            got = watson.call("frames", approved=True, path=path)
            self.assertTrue(got["ok"], got)
            self.assertEqual(got["frames"], 3)
            self.assertEqual(got["projects"]["empire"]["seconds"], 120.0)
            self.assertEqual(got["projects"]["empire"]["minutes"], 2.0)
            self.assertEqual(got["projects"]["docs"]["seconds"], 30.0)
            self.assertEqual(got["total_hours"], 0.04)

    def test_watson_start_needs_project_and_approval(self):
        from brain import repo14_017_watson as watson
        with self.assertRaises(PermissionError):
            watson.call("start", project="empire")
        self.assertFalse(watson.call("start", approved=True)["ok"])


class HamsterSqliteTests(unittest.TestCase):
    def _db(self, tmp, with_schema=True):
        import sqlite3
        path = os.path.join(tmp, "hamster.db")
        con = sqlite3.connect(path)
        if with_schema:
            con.execute("CREATE TABLE category (id INTEGER PRIMARY KEY, name TEXT)")
            con.execute("CREATE TABLE activity (id INTEGER PRIMARY KEY, name TEXT,"
                        " category_id INTEGER)")
            con.execute("CREATE TABLE fact (id INTEGER PRIMARY KEY, activity_id INTEGER,"
                        " start_time REAL, end_time REAL)")
            con.execute("INSERT INTO activity (id, name) VALUES (1, 'coding')")
            con.execute("INSERT INTO activity (id, name) VALUES (2, 'email')")
            con.execute("INSERT INTO fact (activity_id, start_time, end_time)"
                        " VALUES (1, 1000.0, 4600.0)")
            con.execute("INSERT INTO fact (activity_id, start_time, end_time)"
                        " VALUES (2, 5000.0, 5600.0)")
            con.execute("INSERT INTO fact (activity_id, start_time, end_time)"
                        " VALUES (1, 6000.0, NULL)")
        else:
            con.execute("CREATE TABLE something_else (id INTEGER PRIMARY KEY)")
        con.commit()
        con.close()
        return path

    def test_schema_is_reported(self):
        from brain import repo14_018_hamster as hamster
        with tempfile.TemporaryDirectory() as tmp:
            got = hamster.call("schema", approved=True, path=self._db(tmp))
            self.assertTrue(got["ok"], got)
            self.assertIn("fact", got["tables"])
            self.assertIn("start_time", got["columns"]["fact"])

    def test_summary_hours(self):
        from brain import repo14_018_hamster as hamster
        with tempfile.TemporaryDirectory() as tmp:
            got = hamster.call("summary", approved=True, path=self._db(tmp))
            self.assertTrue(got["ok"], got)
            self.assertEqual(got["rows"], 3)
            self.assertEqual(got["open_rows"], 1)          # NULL end_time
            self.assertEqual(got["total_hours"], 1.17)     # (3600+600)/3600 = 1.17
            self.assertEqual(got["activities"][0]["activity"], "coding")
            self.assertEqual(got["activities"][0]["hours"], 1.0)

    def test_unknown_schema_is_refused_not_guessed(self):
        from brain import repo14_018_hamster as hamster
        with tempfile.TemporaryDirectory() as tmp:
            got = hamster.call("summary", approved=True,
                               path=self._db(tmp, with_schema=False))
            self.assertFalse(got["ok"])
            self.assertIn("nahi mile", got["error"])
            self.assertEqual(got["tables"], ["something_else"])


class DeltaChatSqliteTests(unittest.TestCase):
    """#131 DeltaChat — local dc.db read-only adapter."""

    def _db(self, tmp):
        import sqlite3
        path = os.path.join(tmp, "dc.db")
        con = sqlite3.connect(path)
        con.execute("CREATE TABLE chats (id INTEGER PRIMARY KEY, name TEXT)")
        con.execute("CREATE TABLE contacts (id INTEGER PRIMARY KEY, name TEXT)")
        con.execute("CREATE TABLE msgs (id INTEGER PRIMARY KEY, chat_id INTEGER,"
                    " text TEXT, timestamp INTEGER, from_id INTEGER)")
        con.execute("INSERT INTO chats (name) VALUES ('Empire')")
        con.execute("INSERT INTO contacts (name) VALUES ('Hassan')")
        con.execute("INSERT INTO msgs (text, timestamp, from_id)"
                    " VALUES ('hello', 100, 1)")
        con.execute("INSERT INTO msgs (text, timestamp, from_id)"
                    " VALUES ('second', 200, 1)")
        con.commit()
        con.close()
        return path

    def test_schema_and_counts(self):
        from brain import repo14_131_deltachat as dc
        with tempfile.TemporaryDirectory() as tmp:
            path = self._db(tmp)
            got = dc.call("schema", approved=True, path=path)
            self.assertTrue(got["ok"], got)
            self.assertIn("msgs", got["tables"])
            self.assertIn("timestamp", got["columns"]["msgs"])
            summary = dc.call("summary", approved=True, path=path)
            self.assertTrue(summary["ok"], summary)
            self.assertEqual(summary["msgs_count"], 2)
            self.assertEqual(summary["chats_count"], 1)
            self.assertEqual(summary["recent_messages"][0]["text"], "second")

    def test_database_is_opened_read_only(self):
        from brain import repo14_131_deltachat as dc
        with tempfile.TemporaryDirectory() as tmp:
            path = self._db(tmp)
            con = dc._connect(path)
            try:
                with self.assertRaises(Exception):
                    con.execute("DELETE FROM msgs")
                    con.commit()
            finally:
                con.close()

    def test_missing_account_is_honest(self):
        from brain import repo14_131_deltachat as dc
        got = dc.call("schema", approved=True,
                      path="~/definitely-no-deltachat-here/dc.db")
        self.assertFalse(got["ok"])


class CmsContentTests(unittest.TestCase):
    """#86 Decap CMS + #114 Netlify CMS — shared git-based content reader."""

    def _site(self, tmp):
        os.makedirs(os.path.join(tmp, "admin"))
        os.makedirs(os.path.join(tmp, "content", "posts"))
        with open(os.path.join(tmp, "admin", "config.yml"), "w",
                  encoding="utf-8") as fh:
            fh.write("backend:\n  name: git-gateway\n  branch: main\n"
                     "media_folder: static/img\npublic_folder: /img\n"
                     "collections:\n"
                     "  - name: posts\n    label: Posts\n    folder: content/posts\n")
        with open(os.path.join(tmp, "content", "posts", "hello.md"), "w",
                  encoding="utf-8") as fh:
            fh.write("---\ntitle: Hello\ndate: 2026-12-01\n---\nBody text\n")
        with open(os.path.join(tmp, "content", "posts", "draft.md"), "w",
                  encoding="utf-8") as fh:
            fh.write("---\ntitle: Draft\ndraft: true\n---\nDraft body\n")
        return tmp

    def test_front_matter_split(self):
        from brain import cms_content
        meta, body = cms_content.split_front_matter(
            "---\ntitle: X\ndate: 2026-01-01\n---\nHello")
        self.assertEqual(meta["title"], "X")
        self.assertEqual(body.strip(), "Hello")

    def test_scan_collections_and_drafts(self):
        from brain import cms_content
        with tempfile.TemporaryDirectory() as tmp:
            self._site(tmp)
            got = cms_content.scan_content(tmp)
            self.assertTrue(got["ok"], got)
            self.assertEqual(got["collection_count"], 1)
            col = got["collections"][0]
            self.assertEqual(col["entries"], 2)
            self.assertEqual(col["drafts"], 1)
            titles = sorted(i["title"] for i in col["items"])
            self.assertEqual(titles, ["Draft", "Hello"])

    def test_decap_and_netlify_adapters_share_reader(self):
        from brain import repo14_086_decap_cms as decap
        from brain import repo14_114_netlify_cms as netlify
        with tempfile.TemporaryDirectory() as tmp:
            self._site(tmp)
            for mod in (decap, netlify):
                cfg = mod.call("config", approved=True, root=tmp)
                self.assertTrue(cfg["ok"], cfg)
                self.assertEqual(cfg["collections"][0]["name"], "posts")
                summary = mod.call("summary", approved=True, root=tmp)
                self.assertEqual(summary["total_entries"], 2)
                self.assertEqual(summary["total_drafts"], 1)
        self.assertIs(decap.cms_content.scan_content,
                      netlify.cms_content.scan_content)

    def test_missing_config_is_honest(self):
        from brain import repo14_086_decap_cms as decap
        with tempfile.TemporaryDirectory() as tmp:
            got = decap.call("content", approved=True, root=tmp)
            self.assertFalse(got["ok"])
            self.assertEqual(got["reason"], "config_not_found")


class LocalRegistryTests(unittest.TestCase):
    def test_local_adapters_are_discovered(self):
        names = services.adapter_modules()
        for expected in ("repo14_008_super_productivity", "repo14_009_stretchly",
                         "repo14_010_workrave", "repo14_011_safeeyes",
                         "repo14_012_taskwarrior", "repo14_013_timewarrior",
                         "repo14_015_todo_txt_cli", "repo14_016_sleek",
                         "repo14_017_watson", "repo14_018_hamster"):
            self.assertIn(expected, names)

    def test_tools_registered_for_each(self):
        tools = services.tools()
        for slug in ("super_productivity", "stretchly", "workrave", "safeeyes",
                     "taskwarrior", "timewarrior", "todo_txt", "sleek", "watson",
                     "hamster"):
            for suffix in ("api_info", "api_plan", "api_request", "api_call"):
                self.assertIn("%s_%s" % (slug, suffix), tools)

    def test_all_local_plans_say_no_network(self):
        from brain import repo14_016_sleek as sleek
        from brain import repo14_017_watson as watson_mod
        from brain import repo14_018_hamster as hamster
        for mod in (sp, stretchly, workrave, safeeyes, taskwarrior,
                    timewarrior, todo, sleek, watson_mod, hamster):
            plan = mod.plan()
            self.assertEqual(plan["kind"], "local")
            self.assertFalse(plan["network_required"])
            self.assertTrue(plan["approval_required"])


if __name__ == "__main__":
    unittest.main()
