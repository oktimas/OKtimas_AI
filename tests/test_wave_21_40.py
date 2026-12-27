import unittest
from brain.wave_repos_21_40 import (
    status, ovs_spec, frr_spec, vpp_spec, dpdk_spec, iperf3_spec, mtr_spec,
    masscan_spec, zmap_spec, bettercap_spec, aircrack_spec, kismet_spec,
    ntopng_spec, netmaker_spec, firezone_spec, pritunl_spec, openvpn_spec,
    wgeasy_spec,
)

class Wave2140Tests(unittest.TestCase):
    def test_status_counts(self):
        r=status(); self.assertTrue(r["ok"]); self.assertEqual(r["counts"]["total"],20)
        self.assertEqual(r["counts"]["already_integrated"],3)
        self.assertEqual(r["counts"]["native_added"],17)

    def test_ovs(self):
        r=ovs_spec(bridge="br0", op="list"); self.assertTrue(r["ok"]); self.assertEqual(r["bridge"],"br0")

    def test_frr(self):
        r=frr_spec(daemon="bgpd", op="show"); self.assertTrue(r["ok"]); self.assertEqual(r["daemon"],"bgpd")

    def test_vpp(self):
        r=vpp_spec(interface="GigabitEthernet0/8/0", op="show"); self.assertTrue(r["ok"]); self.assertEqual(r["interface"],"GigabitEthernet0/8/0")

    def test_dpdk(self):
        r=dpdk_spec(port="0000:03:00.0", op="list"); self.assertTrue(r["ok"]); self.assertEqual(r["port"],"0000:03:00.0")

    def test_iperf3(self):
        r=iperf3_spec(server="192.168.1.1", op="client"); self.assertTrue(r["ok"]); self.assertEqual(r["server"],"192.168.1.1")

    def test_mtr(self):
        r=mtr_spec(host="8.8.8.8", op="report"); self.assertTrue(r["ok"]); self.assertEqual(r["host"],"8.8.8.8")

    def test_masscan(self):
        r=masscan_spec(targets="10.0.0.0/24", op="scan"); self.assertTrue(r["ok"]); self.assertEqual(r["targets"],"10.0.0.0/24")

    def test_zmap(self):
        r=zmap_spec(targets="10.0.0.0/24", op="scan"); self.assertTrue(r["ok"]); self.assertEqual(r["targets"],"10.0.0.0/24")

    def test_bettercap(self):
        r=bettercap_spec(caplet="net.probe", op="run"); self.assertTrue(r["ok"]); self.assertEqual(r["caplet"],"net.probe")

    def test_aircrack(self):
        r=aircrack_spec(interface="wlan0", op="airmon"); self.assertTrue(r["ok"]); self.assertEqual(r["interface"],"wlan0")

    def test_kismet(self):
        r=kismet_spec(source="wlan0", op="capture"); self.assertTrue(r["ok"]); self.assertEqual(r["source"],"wlan0")

    def test_ntopng(self):
        r=ntopng_spec(interface="eth0", op="overview"); self.assertTrue(r["ok"]); self.assertEqual(r["interface"],"eth0")

    def test_netmaker(self):
        r=netmaker_spec(network="corp", op="list"); self.assertTrue(r["ok"]); self.assertEqual(r["network"],"corp")

    def test_firezone(self):
        r=firezone_spec(rule="allow 443", op="list"); self.assertTrue(r["ok"]); self.assertEqual(r["rule"],"allow 443")

    def test_pritunl(self):
        r=pritunl_spec(server="vpn.example.com", op="list"); self.assertTrue(r["ok"]); self.assertEqual(r["server"],"vpn.example.com")

    def test_openvpn(self):
        r=openvpn_spec(config="/etc/openvpn/client.ovpn", op="status"); self.assertTrue(r["ok"]); self.assertTrue(r["config"].endswith(".ovpn"))

    def test_wgeasy(self):
        r=wgeasy_spec(peer="peer1", op="list"); self.assertTrue(r["ok"]); self.assertEqual(r["peer"],"peer1")

if __name__=='__main__': unittest.main()
