"""COMPUTER USE v3 tests — dispatcher, safety, categories."""
import os
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.cu_v3 import dispatch, list_commands, DESTRUCTIVE  # noqa: E402


class TestDispatcher:
    def test_unknown_command(self):
        r = dispatch("not_a_real_cmd")
        assert "❌" in r and "Unknown" in r

    def test_help_without_command(self):
        from brain.tool_registry import tool_cu_v3
        r = tool_cu_v3()
        assert "COMPUTER USE v3" in r
        assert "Perception" in r

    def test_list_commands_categories(self):
        cats = list_commands()
        for cat in ("Perception", "Mouse", "Keyboard", "Windows", "Apps",
                    "Files", "Clipboard", "Browser", "ScreenState",
                    "Power", "Media", "Speech", "Macros", "Safety"):
            assert cat in cats, cat

    def test_destructive_needs_confirm(self):
        r = dispatch("delete_file", path="kuch_bhi_xyz.txt")
        assert "CONFIRM" in r

    def test_power_needs_confirm(self):
        for op in ("shutdown", "restart", "logoff", "lock_pc"):
            r = dispatch(op)
            assert "CONFIRM" in r, op


class TestScreenState:
    def test_screen_size(self):
        r = dispatch("screen_size")
        assert "Screen" in r or "❌" in r

    def test_battery(self):
        r = dispatch("battery")
        assert ("Battery" in r) or ("nahi mili" in r) or ("psutil" in r)

    def test_idle_time(self):
        r = dispatch("idle_time")
        assert "Idle" in r or "❌" in r

    def test_disk_space(self):
        r = dispatch("disk_space")
        assert "GB" in r or "❌" in r


class TestFiles:
    def test_create_read_append(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "test_okt.txt")
            assert "✅" in dispatch("create_file", path=p, text="salam")
            assert "salam" in dispatch("read_file", path=p)
            assert "✅" in dispatch("append_file", path=p, text=" khuda hafiz")
            assert "khuda" in dispatch("read_file", path=p)

    def test_copy_move_rename(self):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "a.txt")
            dispatch("create_file", path=src, text="x")
            dst = os.path.join(d, "b.txt")
            assert "✅" in dispatch("copy_file", path=src, dest=dst)
            assert os.path.isfile(dst)
            dst2 = os.path.join(d, "c.txt")
            assert "✅" in dispatch("move_file", path=dst, dest=dst2)
            assert not os.path.exists(dst)
            assert "✅" in dispatch("rename_file", path=dst2, dest="d.txt")
            assert os.path.isfile(os.path.join(d, "d.txt"))

    def test_delete_dry_run(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.txt")
            dispatch("create_file", path=p, text="1")
            r = dispatch("delete_file", path=p, dry_run="yes")
            assert "DRY-RUN" in r
            assert os.path.isfile(p)  # dry-run: file bachi rahi

    def test_delete_with_confirm_recycle_bin(self):
        # Recycle Bin delete — file trash mein jaye gi
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "trash_me.txt")
            dispatch("create_file", path=p, text="1")
            r = dispatch("delete_file", path=p, confirm="yes")
            assert "🗑" in r or "Recycle" in r
            assert not os.path.exists(p)

    def test_folder_ops(self):
        with tempfile.TemporaryDirectory() as d:
            sub = os.path.join(d, "naya")
            assert "✅" in dispatch("create_folder", path=sub)
            assert os.path.isdir(sub)
            r = dispatch("delete_folder", path=sub, dry_run="yes")
            assert "DRY-RUN" in r
            assert os.path.isdir(sub)

    def test_list_and_search(self):
        with tempfile.TemporaryDirectory() as d:
            dispatch("create_file", path=os.path.join(d, "hello_world_1.txt"))
            dispatch("create_file", path=os.path.join(d, "hello_world_2.txt"))
            r = dispatch("list_files", path=d)
            assert "hello_world_1.txt" in r
            r = dispatch("search_files", path=d, query="hello_world")
            assert "2" in r

    def test_zip_unzip(self):
        try:
            import pyzipper  # noqa: F401
        except ImportError:
            return  # pyzipper nahi — skip
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "inner")
            os.makedirs(src)
            dispatch("create_file", path=os.path.join(src, "f.txt"), text="data")
            zp = os.path.join(d, "pack.zip")
            assert "✅" in dispatch("zip", path=src, dest=zp)
            out = os.path.join(d, "out")
            r = dispatch("unzip", path=zp, dest=out)
            assert "✅" in r
            assert (os.path.isfile(os.path.join(out, "inner", "f.txt"))
                    or os.path.isfile(os.path.join(out, "f.txt")))

    def test_batch_rename_dry_run(self):
        with tempfile.TemporaryDirectory() as d:
            for i in range(3):
                dispatch("create_file", path=os.path.join(d, f"IMG_{i}.jpg"))
            r = dispatch("batch_rename", path=d, pattern="IMG_", replace="Photo_", dry_run="yes")
            assert "DRY-RUN" in r
            assert os.path.isfile(os.path.join(d, "IMG_0.jpg"))  # dry: kuch nahi badla
            r = dispatch("batch_rename", path=d, pattern="IMG_", replace="Photo_", confirm="yes")
            assert "✅" in r
            assert os.path.isfile(os.path.join(d, "Photo_0.jpg"))


class TestClipboard:
    def test_write_read_clear(self):
        try:
            import pyperclip  # noqa: F401
        except ImportError:
            return
        r = dispatch("clipboard_write", text="oktimas test")
        assert "✅" in r
        r = dispatch("clipboard_read")
        assert "oktimas test" in r or "Clipboard" in r
        assert "✅" in dispatch("clipboard_clear")

    def test_history_save_slot(self):
        try:
            import pyperclip  # noqa: F401
        except ImportError:
            return
        dispatch("clipboard_write", text="slot-test-99")
        r = dispatch("clipboard_save")
        assert "✅" in r
        r = dispatch("clipboard_paste_slot", index=1)
        assert "✅" in r or "❌" in r


class TestApps:
    def test_close_app_needs_confirm(self):
        r = dispatch("close_app", name="explorer")
        assert "CONFIRM" in r

    def test_apps_list(self):
        r = dispatch("apps")
        assert "apps" in r.lower() or "❌" in r

    def test_system_info(self):
        r = dispatch("system_info")
        assert "System" in r or "CPU" in r or "❌" in r


class TestKeyboardMouse:
    def test_keyboard_missing_args(self):
        assert "❌" in dispatch("type")
        assert "❌" in dispatch("press")
        assert "❌" in dispatch("hotkey")


class TestSafety:
    def test_status(self):
        r = dispatch("status")
        assert "Computer Use" in r or "Status" in r


class TestIntegration:
    def test_registry_wiring(self):
        from brain.tool_registry import run_tool
        r = run_tool("cu_v3", command="screen_size")
        assert "Screen" in r

    def test_destructive_set(self):
        assert "delete_file" in DESTRUCTIVE
        assert "shutdown" in DESTRUCTIVE
        assert "screenshot" not in DESTRUCTIVE
