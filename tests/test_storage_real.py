"""Real storage integration tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import storage_integration as st  # noqa: E402

_ENV_KEYS = ("STORAGE_ENV", "STORAGE_ALLOW_LIVE", "STORAGE_ALLOW_WRITE",
             "GOOGLE_DRIVE_ACCESS_TOKEN", "GOOGLE_DRIVE_CREDENTIALS_FILE",
             "DROPBOX_ACCESS_TOKEN", "BOX_ACCESS_TOKEN",
             "EGNYTE_BASE_URL", "EGNYTE_ACCESS_TOKEN",
             "PCLOUD_ACCESS_TOKEN", "PCLOUD_BASE_URL",
             "OWNCLOUD_URL", "OWNCLOUD_USERNAME", "OWNCLOUD_PASSWORD",
             "IPFS_API_URL", "ARWEAVE_BASE_URL")


class _EnvMixin(unittest.TestCase):
    def setUp(self):
        self._saved = {key: os.environ.get(key) for key in _ENV_KEYS}
        for key in _ENV_KEYS:
            os.environ.pop(key, None)

    def tearDown(self):
        for key, value in self._saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


class InfoTests(unittest.TestCase):
    def test_metadata(self):
        info = st.storage_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(st, cap, None)), cap)


class BuilderTests(_EnvMixin):
    def test_egnyte_builder(self):
        os.environ["EGNYTE_BASE_URL"] = "https://acme.egnyte.com"
        os.environ["EGNYTE_ACCESS_TOKEN"] = "eg-tok"
        out = st.egnyte_build_request("/Shared/Docs", {"list": 1})
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"],
                         "https://acme.egnyte.com/pubapi/v1/fs/Shared/Docs?list=1")
        self.assertEqual(out["headers"]["Authorization"], "Bearer eg-tok")

    def test_pcloud_builder(self):
        os.environ["PCLOUD_ACCESS_TOKEN"] = "pc-tok"
        out = st.pcloud_build_request("listfolder", {"folderid": 0})
        self.assertTrue(out["ok"], out)
        self.assertIn("https://api.pcloud.com/listfolder?", out["url"])
        self.assertIn("access_token=pc-tok", out["url"])
        self.assertIn("folderid=0", out["url"])

    def test_owncloud_builder(self):
        os.environ["OWNCLOUD_URL"] = "https://cloud.example"
        os.environ["OWNCLOUD_USERNAME"] = "ali"
        os.environ["OWNCLOUD_PASSWORD"] = "pw"
        out = st.owncloud_build_request("Docs", "PROPFIND", 1)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"], "https://cloud.example/remote.php/dav/files/ali/Docs")
        self.assertEqual(out["auth"], ("ali", "pw"))
        self.assertEqual(out["headers"]["Depth"], "1")

    def test_ipfs_base(self):
        os.environ["IPFS_API_URL"] = "http://ipfs.local:5001"
        self.assertEqual(st._ipfs_base(), "http://ipfs.local:5001")
        os.environ.pop("IPFS_API_URL")
        self.assertEqual(st._ipfs_base(), "http://127.0.0.1:5001")


class SdkClientTests(_EnvMixin):
    def test_dropbox_client(self):
        os.environ["DROPBOX_ACCESS_TOKEN"] = "tok"
        client, info = st._dropbox_client()
        self.assertTrue(info["ok"], info)
        self.assertTrue(hasattr(client, "files_list_folder"))
        self.assertTrue(hasattr(client, "files_download_to_file"))

    def test_box_client(self):
        os.environ["BOX_ACCESS_TOKEN"] = "tok"
        client, info = st._box_client()
        self.assertTrue(info["ok"], info)
        self.assertTrue(hasattr(client, "files"))
        self.assertTrue(hasattr(client, "folders"))
        self.assertTrue(hasattr(client, "users"))

    def test_missing_tokens(self):
        self.assertIn("DROPBOX_ACCESS_TOKEN", st.dropbox_list_folder()["error"])
        self.assertIn("BOX_ACCESS_TOKEN", st.box_get_user_me()["error"])
        self.assertIn("GOOGLE_DRIVE_ACCESS_TOKEN", st.gdrive_list_files()["error"])
        self.assertIn("EGNYTE_BASE_URL", st.egnyte_list_folder()["error"])
        self.assertIn("PCLOUD_ACCESS_TOKEN", st.pcloud_userinfo()["error"])
        self.assertIn("OWNCLOUD_URL", st.owncloud_list()["error"])


class GateTests(_EnvMixin):
    def test_production_gate(self):
        os.environ["DROPBOX_ACCESS_TOKEN"] = "tok"
        os.environ["STORAGE_ENV"] = "production"
        _, info = st._dropbox_client()
        self.assertFalse(info["ok"])
        self.assertIn("Tier 3", info["error"])
        os.environ["STORAGE_ALLOW_LIVE"] = "1"
        _, info2 = st._dropbox_client()
        self.assertTrue(info2["ok"], info2)

    def test_write_gate(self):
        os.environ["IPFS_API_URL"] = "http://127.0.0.1:5001"
        out = st.ipfs_add(b"hello", "hello.txt")
        self.assertFalse(out["ok"])
        self.assertIn("STORAGE_ALLOW_WRITE", out["error"])

    def test_input_guards(self):
        self.assertIn("file_id", st.gdrive_get_file_metadata("")["error"])
        self.assertIn("file_id", st.box_get_file("")["error"])
        self.assertIn("cid", st.ipfs_cat("")["error"])
        self.assertIn("tx_id", st.arweave_get_transaction("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
