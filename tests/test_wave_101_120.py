import unittest
from brain.wave_repos_101_120 import (
    status, box2d_spec, rapier_spec, jolt_spec, cannon_spec,
    colyseus_spec, nakama_spec, mirror_spec, mindustry_spec,
    openra_spec, luanti_spec, cataclysm_spec, openttd_spec,
    lila_spec, stockfish_spec, lc0_spec, chess_spec, katago_spec,
    pgx_spec, sunfish_spec,
)

class Wave101120Tests(unittest.TestCase):
    def test_status_counts(self):
        r=status(); self.assertTrue(r["ok"]); self.assertEqual(r["counts"]["total"],20)
        self.assertEqual(r["counts"]["already_integrated"],1)
        self.assertEqual(r["counts"]["native_added"],19)

    def test_box2d(self):
        r=box2d_spec("gravity=(0,9.8)", op="step"); self.assertTrue(r["ok"]); self.assertEqual(r["op"],"step")

    def test_rapier(self):
        r=rapier_spec("gravity=(0,-9.81)", op="step"); self.assertTrue(r["ok"]); self.assertEqual(r["op"],"step")

    def test_jolt(self):
        r=jolt_spec("bodies=100", op="step"); self.assertTrue(r["ok"]); self.assertEqual(r["op"],"step")

    def test_cannon(self):
        r=cannon_spec("gravity=(0,-9.81)", op="step"); self.assertTrue(r["ok"]); self.assertEqual(r["op"],"step")

    def test_colyseus(self):
        r=colyseus_spec(room="room_1", op="join"); self.assertTrue(r["ok"]); self.assertEqual(r["room"],"room_1")

    def test_nakama(self):
        r=nakama_spec(account="user1", op="authenticate"); self.assertTrue(r["ok"]); self.assertEqual(r["account"],"user1")

    def test_mirror(self):
        r=mirror_spec(network="lan", op="connect"); self.assertTrue(r["ok"]); self.assertEqual(r["network"],"lan")

    def test_mindustry(self):
        r=mindustry_spec(map_name="desert", op="start"); self.assertTrue(r["ok"]); self.assertEqual(r["map"],"desert")

    def test_openra(self):
        r=openra_spec(mod="ra", op="launch"); self.assertTrue(r["ok"]); self.assertEqual(r["mod"],"ra")

    def test_luanti(self):
        r=luanti_spec(world="survival", op="join"); self.assertTrue(r["ok"]); self.assertEqual(r["world"],"survival")

    def test_cataclysm(self):
        r=cataclysm_spec(character="survivor", op="start"); self.assertTrue(r["ok"]); self.assertEqual(r["character"],"survivor")

    def test_openttd(self):
        r=openttd_spec(map_name="temperate", op="start"); self.assertTrue(r["ok"]); self.assertEqual(r["map"],"temperate")

    def test_lila(self):
        r=lila_spec(game_id="abc123", op="play"); self.assertTrue(r["ok"]); self.assertEqual(r["game_id"],"abc123")

    def test_stockfish(self):
        r=stockfish_spec(fen="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", op="go"); self.assertTrue(r["ok"]); self.assertTrue(r["fen"].startswith("rnbq"))

    def test_lc0(self):
        r=lc0_spec(fen="startpos", op="go"); self.assertTrue(r["ok"]); self.assertEqual(r["fen"],"startpos")

    def test_python_chess(self):
        r=chess_spec(fen="startpos", op="moves"); self.assertTrue(r["ok"]); self.assertEqual(r["fen"],"startpos")

    def test_katago(self):
        r=katago_spec(sgf="(;B[pd])", op="analyze"); self.assertTrue(r["ok"]); self.assertTrue(r["sgf"].startswith("("))

    def test_pgx(self):
        r=pgx_spec(state="empty", op="step"); self.assertTrue(r["ok"]); self.assertEqual(r["state"],"empty")

    def test_sunfish(self):
        r=sunfish_spec(fen="startpos", op="search"); self.assertTrue(r["ok"]); self.assertEqual(r["fen"],"startpos")

if __name__=='__main__': unittest.main()
