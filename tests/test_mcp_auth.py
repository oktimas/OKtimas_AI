"""MCP Auth Layer tests — JWT/PKCE/scopes/rate-gate/metadata/audit.

Fully offline + deterministic (injectable clock, tmp config/audit, env secret).
"""
import hashlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import mcp_auth as ma

TEST_SECRET = "unit-test-jwt-secret"
DEMO_KEY = "oktimas-demo-secret"

CONFIG_YAML = """
version: "1.0.0-oktimas-port"
issuer: "https://auth.example.test"
audience: "oktimas-mcp"
resource: "http://127.0.0.1:8765"
leeway: 30
algorithms: [HS256]
scopes_supported: [mcp:read, mcp:write, mcp:admin]
clients:
  demo:
    secret_sha256: "%s"
    scopes: [mcp:read, mcp:write]
    rate: {capacity: 30, refill_per_sec: 1.0}
  jwt-agent:
    jwt_only: true
    scopes: [mcp:read, mcp:write, mcp:admin]
    rate: {capacity: 120, refill_per_sec: 2.0}
""" % hashlib.sha256(DEMO_KEY.encode()).hexdigest()


class AuthCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_MCP_AUTH_CONFIG", "OKTIMAS_MCP_AUTH_AUDIT_LOG",
            "OKTIMAS_MCP_JWT_SECRET", "OKTIMAS_MCP_RESOURCE_URL",
            "OKTIMAS_MCP_ISSUER")}
        self.cfg_path = Path(self.tmp.name) / "mcp_auth.yaml"
        self.cfg_path.write_text(CONFIG_YAML, encoding="utf-8")
        self.audit_path = Path(self.tmp.name) / "audit.jsonl"
        os.environ["OKTIMAS_MCP_AUTH_CONFIG"] = str(self.cfg_path)
        os.environ["OKTIMAS_MCP_AUTH_AUDIT_LOG"] = str(self.audit_path)
        os.environ["OKTIMAS_MCP_JWT_SECRET"] = TEST_SECRET
        os.environ.pop("OKTIMAS_MCP_RESOURCE_URL", None)
        os.environ.pop("OKTIMAS_MCP_ISSUER", None)
        ma.reload_config()

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        ma._CONFIG = None


class BearerTests(AuthCase):
    def test_parse_ok(self):
        self.assertEqual(ma.parse_bearer("Bearer abc"), "abc")
        self.assertEqual(ma.parse_bearer("  bearer   xyz  "), "xyz")

    def test_parse_reject(self):
        for h in ("", "Basic abc", "Bearer", "Bearer a b", "abc"):
            self.assertIsNone(ma.parse_bearer(h), h)

    def test_mask_and_compare(self):
        self.assertEqual(ma.mask("sk-123456"), "sk-1…")
        self.assertEqual(ma.mask(""), "")
        self.assertTrue(ma.constant_time_eq("a", "a"))
        self.assertFalse(ma.constant_time_eq("a", "b"))
        self.assertFalse(ma.constant_time_eq("", "a"))


class PkceTests(AuthCase):
    def test_pair_shape(self):
        p = ma.pkce_pair()
        self.assertEqual(p["method"], "S256")
        self.assertTrue(43 <= len(p["verifier"]) <= 128)
        self.assertNotIn("=", p["challenge"])

    def test_verify_roundtrip(self):
        p = ma.pkce_pair()
        self.assertTrue(ma.pkce_verify(p["verifier"], p["challenge"]))

    def test_verify_wrong(self):
        p = ma.pkce_pair()
        self.assertFalse(ma.pkce_verify("x" * 50, p["challenge"]))
        self.assertFalse(ma.pkce_verify(p["verifier"], "bad"))

    def test_plain_rejected(self):
        with self.assertRaises(ma.AuthError):
            ma.pkce_verify("abc", "abc", method="plain")

    def test_bad_verifier_length(self):
        with self.assertRaises(ma.AuthError):
            ma.pkce_pair(verifier="short")


class JwtTests(AuthCase):
    def _tok(self, **claims):
        body = {"sub": "hassan", "aud": "oktimas-mcp",
                "iss": "https://auth.example.test", "exp": 2000,
                "scope": "mcp:read mcp:write"}
        body.update(claims)
        return ma.jwt_encode(body, TEST_SECRET)

    def test_roundtrip(self):
        claims = ma.jwt_decode(self._tok(), TEST_SECRET, now=1000,
                               audience="oktimas-mcp",
                               issuer="https://auth.example.test")
        self.assertEqual(claims["sub"], "hassan")
        self.assertEqual(claims["_header"]["alg"], "HS256")

    def test_bad_signature(self):
        with self.assertRaises(ma.AuthError) as ctx:
            ma.jwt_decode(self._tok(), "wrong-secret", now=1000)
        self.assertEqual(ctx.exception.code, "bad_signature")

    def test_expired(self):
        with self.assertRaises(ma.AuthError) as ctx:
            ma.jwt_decode(self._tok(exp=900), TEST_SECRET, now=1000)
        self.assertEqual(ctx.exception.code, "token_expired")

    def test_leeway_allows_recent_expiry(self):
        claims = ma.jwt_decode(self._tok(exp=980), TEST_SECRET, now=1000,
                               leeway=30)
        self.assertTrue(claims)

    def test_nbf_future(self):
        with self.assertRaises(ma.AuthError) as ctx:
            ma.jwt_decode(self._tok(nbf=2000), TEST_SECRET, now=1000)
        self.assertEqual(ctx.exception.code, "token_not_yet_valid")

    def test_iat_future(self):
        with self.assertRaises(ma.AuthError) as ctx:
            ma.jwt_decode(self._tok(iat=2000), TEST_SECRET, now=1000)
        self.assertEqual(ctx.exception.code, "bad_iat")

    def test_audience_mismatch(self):
        with self.assertRaises(ma.AuthError) as ctx:
            ma.jwt_decode(self._tok(), TEST_SECRET, now=1000,
                          audience="other-api")
        self.assertEqual(ctx.exception.code, "invalid_audience")

    def test_issuer_mismatch(self):
        with self.assertRaises(ma.AuthError) as ctx:
            ma.jwt_decode(self._tok(), TEST_SECRET, now=1000,
                          issuer="https://evil.test")
        self.assertEqual(ctx.exception.code, "invalid_issuer")

    def test_missing_exp(self):
        tok = ma.jwt_encode({"sub": "x"}, TEST_SECRET)
        with self.assertRaises(ma.AuthError) as ctx:
            ma.jwt_decode(tok, TEST_SECRET, now=1000)
        self.assertEqual(ctx.exception.code, "missing_exp")

    def test_alg_none_rejected(self):
        header = ma._b64url(json.dumps({"alg": "none", "typ": "JWT"}).encode())
        payload = ma._b64url(json.dumps({"exp": 9999}).encode())
        tok = "%s.%s." % (header, payload)
        with self.assertRaises(ma.AuthError) as ctx:
            ma.jwt_decode(tok, TEST_SECRET, now=1000)
        self.assertEqual(ctx.exception.code, "alg_none_rejected")

    def test_alg_not_allowed(self):
        tok = ma.jwt_encode({"exp": 2000}, TEST_SECRET, alg="HS512")
        with self.assertRaises(ma.AuthError) as ctx:
            ma.jwt_decode(tok, TEST_SECRET, now=1000,
                          algorithms=["HS256"])
        self.assertEqual(ctx.exception.code, "alg_not_allowed")

    def test_hs512_roundtrip(self):
        tok = ma.jwt_encode({"exp": 2000}, TEST_SECRET, alg="HS512")
        claims = ma.jwt_decode(tok, TEST_SECRET, algorithms=["HS512"],
                               now=1000)
        self.assertTrue(claims)

    def test_malformed(self):
        for tok in ("abc", "a.b.c", "!!.??.$$"):
            with self.assertRaises(ma.AuthError):
                ma.jwt_decode(tok, TEST_SECRET, now=1000)

    def test_missing_secret(self):
        with self.assertRaises(ma.AuthError) as ctx:
            ma.jwt_decode(self._tok(), "", now=1000)
        self.assertEqual(ctx.exception.code, "missing_secret")


class ScopeTests(AuthCase):
    def test_parse(self):
        self.assertEqual(ma.scopes_parse("a, b  c"), ["a", "b", "c"])
        self.assertEqual(ma.scopes_parse(["a", "b"]), ["a", "b"])
        self.assertEqual(ma.scopes_parse(None), [])

    def test_allow(self):
        self.assertTrue(ma.scopes_allow(["mcp:read"], ["mcp:read"]))
        self.assertTrue(ma.scopes_allow("mcp:read mcp:write", "mcp:read"))
        self.assertFalse(ma.scopes_allow(["mcp:read"], ["mcp:admin"]))
        # wildcard over-grant jaan bujh kar support nahi
        self.assertFalse(ma.scopes_allow(["mcp:*"], ["mcp:read"]))


class BucketTests(AuthCase):
    def test_drain_then_refuse(self):
        b = ma.TokenBucket(capacity=2, refill_per_sec=0, now=100)
        self.assertTrue(b.allow(now=100))
        self.assertTrue(b.allow(now=100))
        self.assertFalse(b.allow(now=100))

    def test_refill_over_time(self):
        b = ma.TokenBucket(capacity=2, refill_per_sec=1, now=100)
        self.assertTrue(b.allow(now=100))
        self.assertTrue(b.allow(now=100))
        self.assertFalse(b.allow(now=100.2))
        self.assertTrue(b.allow(now=101))

    def test_snapshot(self):
        b = ma.TokenBucket(capacity=3, refill_per_sec=0, now=100)
        b.allow(now=100)
        snap = b.snapshot(now=100)
        self.assertEqual(snap["tokens"], 2.0)
        self.assertEqual(snap["capacity"], 3.0)


class ConfigTests(AuthCase):
    def test_load_and_validate(self):
        cfg = ma.load_config()
        self.assertEqual(cfg["audience"], "oktimas-mcp")
        self.assertEqual(ma.validate_config(cfg), [])

    def test_validate_catches_problems(self):
        errs = ma.validate_config({"clients": {"x": {"scopes": []}},
                                   "algorithms": ["RS256"]})
        self.assertTrue(any("secret_sha256" in e for e in errs))
        self.assertTrue(any("scopes khaali" in e for e in errs))
        self.assertTrue(any("RS256" in e for e in errs))

    def test_missing_config(self):
        os.environ["OKTIMAS_MCP_AUTH_CONFIG"] = str(
            Path(self.tmp.name) / "nope.yaml")
        ma._CONFIG = None
        with self.assertRaises(ma.AuthError) as ctx:
            ma.load_config()
        self.assertEqual(ctx.exception.code, "config_missing")

    def test_reload_sees_changes(self):
        self.cfg_path.write_text(CONFIG_YAML.replace(
            "oktimas-mcp", "oktimas-mcp-v2"), encoding="utf-8")
        cfg = ma.reload_config()
        self.assertEqual(cfg["audience"], "oktimas-mcp-v2")


class MetadataTests(AuthCase):
    def test_resource_metadata_shape(self):
        doc = ma.resource_metadata()
        self.assertEqual(doc["resource"], "http://127.0.0.1:8765")
        self.assertIn("authorization_servers", doc)
        self.assertEqual(doc["bearer_methods_supported"], ["header"])
        self.assertTrue(doc["resource_metadata_url"].endswith(
            "/.well-known/oauth-protected-resource"))
        self.assertIn("mcp:read", doc["scopes_supported"])

    def test_as_metadata_shape(self):
        doc = ma.as_metadata()
        self.assertEqual(doc["issuer"], "https://auth.example.test")
        self.assertTrue(doc["authorization_endpoint"].endswith("/authorize"))
        self.assertTrue(doc["token_endpoint"].endswith("/token"))
        self.assertEqual(doc["code_challenge_methods_supported"], ["S256"])

    def test_env_base_url_override(self):
        os.environ["OKTIMAS_MCP_RESOURCE_URL"] = "https://mcp.example.test/"
        doc = ma.resource_metadata()
        self.assertEqual(doc["resource"], "https://mcp.example.test")
        self.assertTrue(doc["resource_metadata_url"].startswith(
            "https://mcp.example.test/"))


class GateTests(AuthCase):
    def test_missing_bearer_is_401(self):
        gate = ma.AuthGate()
        res = gate.check({}, ["mcp:read"], now=1000)
        self.assertFalse(res["allowed"])
        self.assertEqual(res["status"], 401)
        self.assertEqual(res["reason"], "missing_bearer")
        self.assertIn("resource_metadata=", res["www_authenticate"])

    def test_api_key_ok(self):
        gate = ma.AuthGate()
        res = gate.check({"Authorization": "Bearer " + DEMO_KEY},
                         ["mcp:read"], now=1000)
        self.assertTrue(res["allowed"])
        self.assertEqual(res["client"], "demo")
        self.assertEqual(res["status"], 200)
        self.assertEqual(res["token_preview"], "okti…")

    def test_api_key_wrong_is_401(self):
        gate = ma.AuthGate()
        res = gate.check({"authorization": "Bearer nope"}, ["mcp:read"],
                         now=1000)
        self.assertFalse(res["allowed"])
        self.assertEqual(res["reason"], "invalid_token")

    def test_insufficient_scope_is_403(self):
        gate = ma.AuthGate()
        res = gate.check({"Authorization": "Bearer " + DEMO_KEY},
                         ["mcp:admin"], now=1000)
        self.assertEqual(res["status"], 403)
        self.assertEqual(res["reason"], "insufficient_scope")

    def test_rate_limited_429(self):
        cfg = json.loads(json.dumps(ma.load_config()))
        cfg["clients"]["demo"]["rate"] = {"capacity": 1,
                                          "refill_per_sec": 0}
        gate = ma.AuthGate(cfg, now=1000)
        hdrs = {"Authorization": "Bearer " + DEMO_KEY}
        self.assertTrue(gate.check(hdrs, [], now=1000)["allowed"])
        res = gate.check(hdrs, [], now=1000)
        self.assertEqual(res["status"], 429)
        self.assertEqual(res["reason"], "rate_limited")

    def test_jwt_ok(self):
        tok = ma.jwt_encode({"sub": "agent-1", "scope": "mcp:read",
                             "aud": "oktimas-mcp",
                             "iss": "https://auth.example.test",
                             "exp": 2000}, TEST_SECRET)
        gate = ma.AuthGate()
        res = gate.check({"Authorization": "Bearer " + tok}, ["mcp:read"],
                         now=1000)
        self.assertTrue(res["allowed"])
        self.assertEqual(res["client"], "agent-1")

    def test_jwt_expired_is_401(self):
        tok = ma.jwt_encode({"sub": "a", "aud": "oktimas-mcp",
                             "iss": "https://auth.example.test",
                             "exp": 900}, TEST_SECRET)
        res = ma.AuthGate().check({"Authorization": "Bearer " + tok}, [],
                                  now=1000)
        self.assertEqual(res["status"], 401)
        self.assertEqual(res["reason"], "token_expired")

    def test_headers_as_json_string(self):
        res = ma.AuthGate().check(
            json.dumps({"authorization": "Bearer " + DEMO_KEY}),
            ["mcp:read"], now=1000)
        self.assertTrue(res["allowed"])

    def test_gate_writes_audit(self):
        ma.AuthGate().check({"Authorization": "Bearer " + DEMO_KEY},
                            ["mcp:read"], now=1000)
        rows = self.audit_path.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(rows), 1)
        row = json.loads(rows[0])
        self.assertEqual(row["tool"], "mcp_auth")
        self.assertEqual(row["status"], "allow")
        self.assertNotIn(DEMO_KEY, rows[0])

    def test_deny_also_audited(self):
        ma.AuthGate().check({}, ["mcp:read"], now=1000)
        row = json.loads(self.audit_path.read_text(
            encoding="utf-8").splitlines()[0])
        self.assertEqual(row["status"], "deny")


class ViewTests(AuthCase):
    def test_status_view(self):
        out = ma.status_view()
        self.assertIn("MCP AUTH LAYER", out)
        self.assertIn("clients: 2", out)
        self.assertIn("config valid", out)

    def test_clients_view(self):
        out = ma.clients_view()
        self.assertIn("demo", out)
        self.assertIn("jwt-agent", out)
        self.assertIn("mcp:admin", out)

    def test_audit_tail_empty_and_rows(self):
        self.assertIn("khaali", ma.audit_tail())
        ma.AuthGate().check({}, [], now=1000)
        self.assertIn("MCP AUTH AUDIT", ma.audit_tail())


class ToolTests(AuthCase):
    def test_check_op(self):
        self.assertIn("MCP AUTH LAYER", ma.tool_mcp_auth(op="check"))

    def test_config_show_masks_secrets(self):
        out = ma.tool_mcp_auth(op="config_show")
        digest = hashlib.sha256(DEMO_KEY.encode()).hexdigest()
        self.assertNotIn(digest, out)
        self.assertIn("masked", out)

    def test_pkce_op(self):
        data = json.loads(ma.tool_mcp_auth(op="pkce"))
        self.assertEqual(data["method"], "S256")
        self.assertTrue(data["challenge"])

    def test_metadata_op(self):
        data = json.loads(ma.tool_mcp_auth(op="metadata"))
        self.assertIn("protected_resource", data)
        self.assertIn("authorization_server", data)

    def test_limits_op(self):
        data = json.loads(ma.tool_mcp_auth(op="limits"))
        self.assertTrue(data["rate_limits"])

    def test_gate_op(self):
        out = ma.tool_mcp_auth(op="gate",
                               headers=json.dumps(
                                   {"authorization": "Bearer " + DEMO_KEY}),
                               scopes="mcp:read")
        self.assertTrue(json.loads(out)["allowed"])

    def test_validate_error_is_honest(self):
        out = ma.tool_mcp_auth(op="validate", token="bad.token.here")
        self.assertIn("❌", out)

    def test_token_mint_and_validate(self):
        minted = json.loads(ma.tool_mcp_auth(
            op="token", scopes="mcp:read",
            claims=json.dumps({"sub": "mint-test"})))
        out = ma.tool_mcp_auth(op="validate", token=minted["token"])
        data = json.loads(out)
        self.assertEqual(data["claims"]["sub"], "mint-test")

    def test_unknown_op(self):
        self.assertIn("❌", ma.tool_mcp_auth(op="nope"))

    def test_tool_never_raises(self):
        out = ma.tool_mcp_auth(op="gate", headers="not-json{",
                               scopes="mcp:read")
        self.assertIsInstance(out, str)


class DispatcherTests(AuthCase):
    def test_non_matching_returns_none(self):
        self.assertIsNone(ma.handle_mcp_auth_command("media check"))

    def test_check_route(self):
        self.assertIn("MCP AUTH LAYER",
                      ma.handle_mcp_auth_command("mcpauth"))

    def test_gate_route(self):
        cmd = 'mcpauth gate {"authorization": "Bearer %s"} mcp:read' \
            % DEMO_KEY
        self.assertTrue(json.loads(
            ma.handle_mcp_auth_command(cmd))["allowed"])

    def test_unknown_sub(self):
        self.assertIn("mcpauth ops",
                      ma.handle_mcp_auth_command("mcpauth bogus"))


if __name__ == "__main__":
    unittest.main()
