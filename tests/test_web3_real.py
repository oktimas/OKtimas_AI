"""Real web3 integration tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import web3_integration as w3  # noqa: E402

_ENV_KEYS = ("WEB3_ENV", "WEB3_ALLOW_LIVE", "WEB3_ALLOW_WRITE",
             "ETH_RPC_URL", "ETHERSCAN_API_KEY", "SOLANA_RPC_URL",
             "BITCOIN_RPC_URL", "BITCOIN_RPC_USER", "BITCOIN_RPC_PASSWORD",
             "COINGECKO_API_KEY")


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
        info = w3.web3_get_info()
        self.assertTrue(info["available"])
        self.assertTrue(info["solana_solders_available"])
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(w3, cap, None)), cap)


class AbiTests(unittest.TestCase):
    def test_known_selectors(self):
        self.assertEqual(w3.function_selector("balanceOf(address)"), "0x70a08231")
        self.assertEqual(w3.function_selector("transfer(address,uint256)"), "0xa9059cbb")
        self.assertEqual(w3.function_selector("latestRoundData()"), "0xfeaf968c")
        self.assertEqual(w3.function_selector("slot0()"), "0x3850c7bd")
        self.assertEqual(w3.function_selector("decimals()"), "0x313ce567")
        self.assertEqual(w3.function_selector("totalSupply()"), "0x18160ddd")
        self.assertEqual(w3.function_selector("resolver(bytes32)"), "0x0178b8bf")
        self.assertEqual(w3.function_selector("getReserveData(address)"), "0x35ea6a75")
        self.assertEqual(w3.function_selector("exchangeRateStored()"), "0x182df0f5")
        # Rocket Pool rETH getExchangeRate() == 0x679aefce (well-known selector)
        self.assertEqual(w3.function_selector("getExchangeRate()"), "0x679aefce")

    def test_encode_call_balance_of(self):
        out = w3.encode_call("balanceOf(address)", ["0x000000000000000000000000000000000000dEaD"])
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["data"],
                         "0x70a08231" + "0" * 24 + "000000000000000000000000000000000000dead")
        self.assertEqual(len(out["data"]), 10 + 64)

    def test_encode_uint_and_bytes32(self):
        out = w3.encode_call("transfer(address,uint256)",
                             ["0x000000000000000000000000000000000000dEaD", 1000])
        self.assertTrue(out["ok"], out)
        self.assertEqual(len(out["data"]), 10 + 128)
        self.assertEqual(out["data"][-64:], format(1000, "064x"))
        nh = w3.ens_namehash("vitalik.eth")
        call = w3.encode_call("resolver(bytes32)", [nh["namehash"]])
        self.assertTrue(call["ok"], call)

    def test_bad_inputs(self):
        self.assertFalse(w3.encode_address("0x123")["ok"])
        self.assertFalse(w3.encode_uint256(-1)["ok"])
        self.assertFalse(w3.encode_call("x()", [object()])["ok"])


class EnsTests(unittest.TestCase):
    def test_namehash_vectors(self):
        self.assertEqual(w3.ens_namehash("")["namehash"], "0x" + "0" * 64)
        self.assertEqual(w3.ens_namehash("eth")["namehash"],
                         "0x93cdeb708b7545dc668eb9280176169d1c33cfd8ed6f04690a0bcc88a93fc4ae")
        self.assertEqual(w3.ens_namehash("vitalik.eth")["namehash"],
                         "0xee6c4522aab0003e8d14cd40a6af439055fd2577951148c14b6cea9a53475835")


class RpcBuilderTests(_EnvMixin):
    def test_eth_build_request(self):
        os.environ["ETH_RPC_URL"] = "https://rpc.example"
        built = w3.eth_build_request("eth_getBalance", ["0xabc", "latest"])
        self.assertTrue(built["ok"], built)
        self.assertEqual(built["url"], "https://rpc.example")
        self.assertEqual(built["body"]["method"], "eth_getBalance")
        self.assertEqual(built["body"]["params"], ["0xabc", "latest"])
        self.assertEqual(built["body"]["jsonrpc"], "2.0")

    def test_default_rpc_urls(self):
        self.assertEqual(w3.web3_config_summary()["eth_rpc_url"], w3.DEFAULT_ETH_RPC)
        self.assertEqual(w3.web3_config_summary()["solana_rpc_url"], w3.DEFAULT_SOLANA_RPC)

    def test_etherscan_requires_key(self):
        out = w3.etherscan_account_balance("0xabc")
        self.assertFalse(out["ok"])
        self.assertIn("ETHERSCAN_API_KEY", out["error"])

    def test_bitcoin_rpc_requires_creds(self):
        out = w3.bitcoin_get_block_count()
        self.assertFalse(out["ok"])
        self.assertIn("BITCOIN_RPC_USER", out["error"])


class ValidatorTests(unittest.TestCase):
    def test_bitcoin_base58_and_bech32(self):
        self.assertTrue(w3.bitcoin_validate_address("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa")["valid"])
        self.assertTrue(w3.bitcoin_validate_address("3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLy")["valid"])
        self.assertFalse(w3.bitcoin_validate_address("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNb")["valid"])
        self.assertTrue(w3.bitcoin_validate_address("bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4")["valid"])
        self.assertFalse(w3.bitcoin_validate_address("bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t5")["valid"])

    def test_solana_address(self):
        self.assertTrue(w3.solana_validate_address("11111111111111111111111111111111")["valid"])
        self.assertFalse(w3.solana_validate_address("not-a-pubkey")["valid"])


class GateTests(_EnvMixin):
    def test_production_gate(self):
        os.environ["WEB3_ENV"] = "production"
        out = w3.eth_build_request("eth_chainId")
        self.assertFalse(out["ok"])
        self.assertIn("Tier 3", out["error"])
        os.environ["WEB3_ALLOW_LIVE"] = "1"
        self.assertTrue(w3.eth_build_request("eth_chainId")["ok"])

    def test_write_gate(self):
        os.environ["BITCOIN_RPC_USER"] = "u"
        os.environ["BITCOIN_RPC_PASSWORD"] = "p"
        out = w3.bitcoin_get_new_address()
        self.assertFalse(out["ok"])
        self.assertIn("WEB3_ALLOW_WRITE", out["error"])

    def test_input_guards(self):
        self.assertIn("address", w3.eth_get_balance("")["error"])
        self.assertIn("tx_hash", w3.eth_get_transaction("")["error"])
        self.assertIn("to and data", w3.eth_call("", "")["error"])
        self.assertIn("ids", w3.coingecko_simple_price("")["error"])
        self.assertIn("slug", w3.defillama_protocol("")["error"])
        self.assertIn("address", w3.solana_get_balance("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
