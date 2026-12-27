"""Real IAM platforms integration tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import iam_platforms_integration as iam  # noqa: E402

_ENV_KEYS = ("KEYCLOAK_URL", "KEYCLOAK_CLIENT_ID", "KEYCLOAK_CLIENT_SECRET", "KEYCLOAK_REALM",
             "CASDOOR_URL", "CASDOOR_CLIENT_ID", "CASDOOR_CLIENT_SECRET", "CASDOOR_ORGANIZATION",
             "SUPERTOKENS_URL", "SUPERTOKENS_API_KEY",
             "KRATOS_URL", "KRATOS_API_KEY", "HYDRA_URL", "HYDRA_API_KEY",
             "OSO_URL", "OSO_API_KEY", "PERMIT_URL", "PERMIT_API_KEY",
             "PERMIT_PROJECT", "PERMIT_ENV", "OPENFGA_URL", "OPENFGA_API_TOKEN",
             "OPENFGA_STORE_ID", "SPICEDB_URL", "SPICEDB_API_TOKEN",
             "IAM_ENV", "IAM_ALLOW_LIVE", "IAM_ALLOW_WRITE")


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
        info = iam.iam_get_info()
        self.assertTrue(info["available"])
        self.assertIn("keycloak", info["platforms"])
        self.assertIn("spicedb", info["platforms"])
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(iam, cap, None)), cap)


class BuilderTests(_EnvMixin):
    def setUp(self):
        super().setUp()
        os.environ["KEYCLOAK_URL"] = "https://kc.example"
        os.environ["KEYCLOAK_CLIENT_ID"] = "kc-client"
        os.environ["KEYCLOAK_CLIENT_SECRET"] = "kc-secret"
        os.environ["CASDOOR_URL"] = "https://casdoor.example"
        os.environ["CASDOOR_CLIENT_ID"] = "cd-client"
        os.environ["CASDOOR_CLIENT_SECRET"] = "cd-secret"
        os.environ["OPENFGA_URL"] = "http://fga.example:8080"
        os.environ["OPENFGA_STORE_ID"] = "store-1"
        os.environ["SPICEDB_URL"] = "http://spice.example:8443"
        os.environ["KRATOS_URL"] = "https://kratos.example"
        os.environ["HYDRA_URL"] = "https://hydra.example"
        os.environ["SUPERTOKENS_URL"] = "https://st.example"
        os.environ["SUPERTOKENS_API_KEY"] = "st-key"
        os.environ["OSO_API_KEY"] = "oso-key"
        os.environ["PERMIT_API_KEY"] = "permit-key"
        os.environ["PERMIT_PROJECT"] = "proj"
        os.environ["PERMIT_ENV"] = "env"

    def test_keycloak_builder(self):
        out = iam.iam_build_request("keycloak", "GET", "/admin/realms/master/users",
                                    token="tok-1")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"], "https://kc.example/admin/realms/master/users")
        self.assertEqual(out["headers"]["Authorization"], "Bearer tok-1")

    def test_supertokens_api_key_header(self):
        out = iam.iam_build_request("supertokens", "GET", "/hello")
        self.assertEqual(out["headers"]["api-key"], "st-key")
        self.assertNotIn("Authorization", out["headers"])

    def test_openfga_defaults_and_body(self):
        out = iam.iam_build_request("openfga", "POST", "/stores/store-1/check",
                                    body={"tuple_key": {"user": "u:1", "relation": "viewer", "object": "doc:1"}})
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"], "http://fga.example:8080/stores/store-1/check")
        self.assertIn("tuple_key", out["body"])

    def test_spicedb_headers(self):
        os.environ["SPICEDB_API_TOKEN"] = "sp-tok"
        out = iam.iam_build_request("spicedb", "POST", "/v1/permissions/check", body={})
        self.assertEqual(out["headers"]["Authorization"], "Bearer sp-tok")

    def test_oso_permit_need_key(self):
        self.assertTrue(iam.iam_build_request("oso", "POST", "/v1/authorize", body={})["ok"])
        os.environ.pop("OSO_API_KEY")
        out = iam.iam_build_request("oso", "POST", "/v1/authorize", body={})
        self.assertFalse(out["ok"])
        self.assertIn("OSO_API_KEY", out["error"])


class GuardTests(_EnvMixin):
    def test_missing_credentials_messages(self):
        self.assertIn("KEYCLOAK_URL", iam.keycloak_list_users()["error"])
        self.assertIn("CASDOOR_URL", iam.casdoor_get_users()["error"])
        self.assertIn("KRATOS_URL", iam.kratos_ready()["error"])
        # openfga / spicedb have localhost defaults -> builder works without env
        out = iam.iam_build_request("openfga", "GET", "/stores")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"], "http://localhost:8080/stores")
        out2 = iam.iam_build_request("spicedb", "GET", "/v1/schema/read")
        self.assertTrue(out2["ok"], out2)
        self.assertEqual(out2["url"], "http://localhost:8443/v1/schema/read")

    def test_production_gate(self):
        os.environ["KRATOS_URL"] = "https://kratos.example"
        os.environ["IAM_ENV"] = "production"
        out = iam.iam_build_request("kratos", "GET", "/health/ready")
        self.assertFalse(out["ok"])
        self.assertIn("Tier 3", out["error"])
        os.environ["IAM_ALLOW_LIVE"] = "1"
        self.assertTrue(iam.iam_build_request("kratos", "GET", "/health/ready")["ok"])

    def test_write_gate(self):
        os.environ["OPENFGA_URL"] = "http://fga.example:8080"
        os.environ["OPENFGA_STORE_ID"] = "store-1"
        out = iam.openfga_write(writes=[{"user": "user:anne", "relation": "viewer", "object": "document:1"}])
        self.assertFalse(out["ok"])
        self.assertIn("IAM_ALLOW_WRITE", out["error"])
        out2 = iam.openfga_create_store("new-store")
        self.assertIn("IAM_ALLOW_WRITE", out2["error"])

    def test_input_guards(self):
        self.assertIn("required", iam.oso_authorize("", "read", "doc")["error"])
        self.assertIn("store_id", iam.openfga_check("u", "r", "o")["error"])
        self.assertIn("required", iam.spicedb_check("", "1", "p", "user", "u")["error"])
        self.assertIn("required", iam.hydra_get_client("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
