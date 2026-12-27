"""Offline tests — nba_api (repo #51) integration."""
from __future__ import annotations

import unittest

from brain import nba_api_integration as nba


class FakeEndpoint:
    def __init__(self, payload):
        self.payload = payload
        self.calls = []

    def __call__(self, **kwargs):
        self.calls.append(kwargs)
        return self.payload


class FakeObjectEndpoint:
    """Mimics an nba_api endpoint object with get_normalized_dict()."""

    def __init__(self, payload):
        self.payload = payload
        self.calls = []

    def __call__(self, **kwargs):
        self.calls.append(kwargs)
        return self

    def get_normalized_dict(self):
        return self.payload


class MetadataTests(unittest.TestCase):
    def test_info_mit(self) -> None:
        info = nba.info()
        self.assertEqual(info["number"], 51)
        self.assertEqual(info["repo"], "https://github.com/swar/nba_api")
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["available"])
        self.assertIn("nba_team_stats", info["native_tools"])


class SeasonTests(unittest.TestCase):
    def test_valid(self) -> None:
        self.assertTrue(nba.normalize_season("2023-24")["ok"])
        self.assertTrue(nba.normalize_season("1999-00")["ok"])

    def test_invalid(self) -> None:
        self.assertFalse(nba.normalize_season("2023")["ok"])
        self.assertFalse(nba.normalize_season("2023-25")["ok"])
        self.assertFalse(nba.normalize_season("")["ok"])
        self.assertFalse(nba.normalize_season(None)["ok"])


class ParseTests(unittest.TestCase):
    def test_list_rows(self) -> None:
        out = nba.parse_rows([{"TEAM_ID": 1, "TEAM_NAME": "Lakers", "PTS": 110.5}])
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"][0]["TEAM_NAME"], "Lakers")
        self.assertEqual(out["rows"][0]["PTS"], 110.5)

    def test_normalized_dict_payload(self) -> None:
        payload = {"TeamStats": [{"TEAM_ID": 1, "TEAM_NAME": "Bulls"}]}
        out = nba.parse_rows(payload)
        self.assertEqual(out["count"], 1)
        self.assertEqual(out["rows"][0]["TEAM_NAME"], "Bulls")

    def test_bad_inputs(self) -> None:
        self.assertFalse(nba.parse_rows(None)["ok"])
        self.assertFalse(nba.parse_rows("nope")["ok"])
        self.assertEqual(nba.parse_rows([1, "x", None])["count"], 0)


class NetworkGateTests(unittest.TestCase):
    def test_team_stats_requires_network(self) -> None:
        out = nba.team_stats("2023-24")
        self.assertFalse(out["ok"])
        self.assertIn("allow_network=True", out["error"])

    def test_team_stats_validates_season_first(self) -> None:
        self.assertFalse(nba.team_stats("bad", allow_network=True)["ok"])

    def test_scoreboard_requires_network(self) -> None:
        out = nba.scoreboard("01/15/2024")
        self.assertFalse(out["ok"])
        self.assertIn("allow_network=True", out["error"])

    def test_bad_date(self) -> None:
        self.assertFalse(nba.scoreboard("2024-01-15", allow_network=True)["ok"])


class InjectedEndpointTests(unittest.TestCase):
    def test_team_stats_with_dict_endpoint(self) -> None:
        fake = FakeEndpoint({"TeamStats": [{"TEAM_NAME": "Nuggets", "PTS": 114.0}]})
        out = nba.team_stats("2023-24", allow_network=True, endpoint=fake)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["rows"][0]["TEAM_NAME"], "Nuggets")
        self.assertEqual(fake.calls[0]["season"], "2023-24")

    def test_team_stats_with_object_endpoint(self) -> None:
        fake = FakeObjectEndpoint({"TeamStats": [{"TEAM_NAME": "Celtics"}]})
        out = nba.team_stats("2023-24", allow_network=True, endpoint=fake)
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"][0]["TEAM_NAME"], "Celtics")

    def test_endpoint_failure_structured(self) -> None:
        def boom(**kwargs):
            raise RuntimeError("timeout")

        out = nba.team_stats("2023-24", allow_network=True, endpoint=boom)
        self.assertFalse(out["ok"])
        self.assertIn("timeout", out["error"])

    def test_scoreboard_with_endpoint(self) -> None:
        fake = FakeEndpoint({"GameHeader": [{"GAME_ID": "001", "HOME_TEAM_ID": 1}]})
        out = nba.scoreboard("01/15/2024", allow_network=True, endpoint=fake)
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"][0]["GAME_ID"], "001")


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        self.assertTrue(nba.tool_season("2023-24")["ok"])
        self.assertFalse(nba.tool_team_stats("2023-24")["ok"])
        self.assertFalse(nba.tool_scoreboard("01/15/2024")["ok"])
        self.assertEqual(nba.tool_info()["name"], "nba_api")


if __name__ == "__main__":
    unittest.main()
