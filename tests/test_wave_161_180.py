import unittest
from brain.wave_repos_rl_finetune import status, torchrl_spec, xtuner_spec, mistral_finetune_spec, nanochat_spec

class Wave161180Tests(unittest.TestCase):
    def test_status(self):
        r=status()
        self.assertTrue(r["ok"])
        self.assertEqual(r["counts"]["total"], 20)
        self.assertEqual(r["counts"]["native_added"], 4)
    def test_torchrl(self):
        r=torchrl_spec(env="Pendulum-v1"); self.assertTrue(r["ok"]); self.assertEqual(r["spec"]["env"],"Pendulum-v1")
    def test_xtuner(self):
        r=xtuner_spec(model="internlm2", method="qlora"); self.assertTrue(r["ok"]); self.assertEqual(r["spec"]["method"],"qlora")
    def test_mistral_finetune(self):
        r=mistral_finetune_spec(model="mistral-nemo", lora_rank=32); self.assertTrue(r["ok"]); self.assertEqual(r["spec"]["lora_rank"],32)
    def test_nanochat(self):
        r=nanochat_spec(model_size="tiny", steps=10); self.assertTrue(r["ok"]); self.assertEqual(r["spec"]["d"],256)

if __name__=='__main__': unittest.main()
