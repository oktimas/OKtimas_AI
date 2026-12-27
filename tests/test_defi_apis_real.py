"""Real Web3/DeFi REST & GraphQL API tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import defi_apis_integration as df  # noqa: E402

_ENV_KEYS = ("DEFI_ENV", "DEFI_ALLOW_LIVE", "DEFI_ALLOW_WRITE",
             "THEGRAPH_API_KEY", "OPENSEA_API_KEY", "ZEROX_API_KEY",
             "ONEINCH_API_KEY", "PYTH_HERMES_URL", "SAFE_TX_URL",
             "SNAPSHOT_URL", "DYDX_INDEXER_URL", "GMX_API_URL",
             "YEARN_API_URL", "WORMHOLESCAN_URL", "LAYERZERO_SCAN_URL",
             "AXELARSCAN_URL")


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
        info = df.defi_get_info()
        self.assertTrue(info["available"])
        self.assertIn("pyth", info["services"])
        self.assertIn("yearn", info["services"])
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(df, cap, None)), cap)


class BuilderTests(_EnvMixin):
    def test_public_builders(self):
        p = df.defi_build_request("pyth", "/v2/updates/price/latest", params={"ids[]": "0xabc"})
        self.assertTrue(p["ok"], p)
        self.assertEqual(p["url"], "https://hermes.pyth.network/v2/updates/price/latest?ids%5B%5D=0xabc")
        lz = df.defi_build_request("layerzero", "/messages/tx/0xdead")
        self.assertEqual(lz["url"], "https://scan.layerzero-api.com/v1/messages/tx/0xdead")
        w = df.defi_build_request("wormhole", "/vaas", params={"pageSize": 5})
        self.assertEqual(w["url"], "https://api.wormholescan.io/api/v1/vaas?pageSize=5")
        a = df.defi_build_request("axelar", "/cross-chain/transfers", params={"size": 3})
        self.assertTrue(a["url"].startswith("https://api.axelarscan.io/cross-chain/transfers?"))
        d = df.defi_build_request("dydx", "/perpetualMarkets")
        self.assertEqual(d["url"], "https://indexer.dydx.trade/v4/perpetualMarkets")
        g = df.defi_build_request("gmx", "/prices/tickers")
        self.assertEqual(g["url"], "https://arbitrum-api.gmxinfra.io/prices/tickers")
        y = df.defi_build_request("yearn", "/chains/1/vaults/all")
        self.assertEqual(y["url"], "https://api.yearn.finance/v1/chains/1/vaults/all")

    def test_safe_builder(self):
        s = df.defi_build_request("safe", "/safes/0xabc/")
        self.assertEqual(s["url"], "https://safe-transaction-mainnet.safe.global/api/v1/safes/0xabc/")
        txs = df.defi_build_request("safe", "/safes/0xabc/multisig-transactions/", params={"limit": 5})
        self.assertIn("limit=5", txs["url"])

    def test_snapshot_builder(self):
        s = df.defi_build_request("snapshot")
        self.assertEqual(s["url"], "https://hub.snapshot.org/graphql")
        self.assertEqual(s["method"], "POST")
        self.assertIn("proposals", s["body"]["query"])

    def test_keyed_builders(self):
        os.environ["THEGRAPH_API_KEY"] = "gk"
        tg = df.defi_build_request("thegraph", "QmSubgraphId")
        self.assertTrue(tg["ok"], tg)
        self.assertEqual(tg["method"], "POST")
        self.assertEqual(tg["url"], "https://gateway.thegraph.com/api/gk/subgraphs/id/QmSubgraphId")
        os.environ["OPENSEA_API_KEY"] = "ok"
        os_ = df.defi_build_request("opensea", "/collections")
        self.assertEqual(os_["headers"]["X-API-KEY"], "ok")
        self.assertEqual(os_["url"], "https://api.opensea.io/api/v2/collections")
        os.environ["ZEROX_API_KEY"] = "zk"
        z = df.defi_build_request("zerox", "/swap/allowance-holder/quote",
                                  params={"buyToken": "USDC", "sellToken": "WETH", "sellAmount": "1"})
        self.assertEqual(z["headers"]["0x-api-key"], "zk")
        self.assertEqual(z["headers"]["0x-version"], "v2")
        self.assertIn("buyToken=USDC", z["url"])
        os.environ["ONEINCH_API_KEY"] = "ik"
        one = df.defi_build_request("oneinch", "/swap/v6.0/1/quote",
                                    params={"src": "0x1", "dst": "0x2", "amount": "10"})
        self.assertEqual(one["headers"]["Authorization"], "Bearer ik")
        self.assertEqual(one["url"], "https://api.1inch.dev/swap/v6.0/1/quote?src=0x1&dst=0x2&amount=10")


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        for svc, path in (("thegraph", "abc"), ("opensea", "/collections"),
                          ("zerox", "/quote"), ("oneinch", "/quote")):
            out = df.defi_build_request(svc, path)
            self.assertFalse(out["ok"], svc)
            self.assertIn("missing credentials", out["error"])

    def test_unknown_service(self):
        out = df.defi_build_request("nope", "/x")
        self.assertFalse(out["ok"])
        self.assertIn("unknown service", out["error"])

    def test_production_gate(self):
        os.environ["DEFI_ENV"] = "production"
        out = df.defi_build_request("pyth", "/v2/updates/price/latest")
        self.assertFalse(out["ok"])
        self.assertIn("Tier 3", out["error"])
        os.environ["DEFI_ALLOW_LIVE"] = "1"
        self.assertTrue(df.defi_build_request("pyth", "/v2/updates/price/latest")["ok"])

    def test_input_guards(self):
        self.assertIn("feed_ids", df.pyth_latest_price([])["error"])
        self.assertIn("tx_hash", df.layerzero_message("")["error"])
        self.assertIn("subgraph_id", df.thegraph_query("", "x")["error"])
        self.assertIn("query", df.snapshot_query("")["error"])
        self.assertIn("safe_address", df.safe_get_safe("")["error"])
        self.assertIn("buy_token", df.zerox_quote("", "", "")["error"])
        self.assertIn("src", df.oneinch_quote(1, "", "", "")["error"])
        self.assertIn("address", df.dydx_address_subaccount("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
