"""Wave 21-40: networking / VPN / security repos.

Already integrated (verified existing module/file) are NOT re-added:
  - headscale -> brain/headscale_integration.py
  - nebula    -> brain/nebula_integration.py
  - zerotier  -> brain/zerotier_integration.py

No upstream source copied. Licenses verified 2026-12-05.
"""

from __future__ import annotations
import json
from typing import Any

VERIFIED = "2026-12-05"
REPOS = [
    {"n":21,"name":"Open vSwitch","repo":"https://github.com/openvswitch/ovs","license":"Apache-2.0","status":"native-added"},
    {"n":22,"name":"FRRouting","repo":"https://github.com/FRRouting/frr","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":23,"name":"FD.io VPP","repo":"https://github.com/FDio/vpp","license":"Apache-2.0","status":"native-added"},
    {"n":24,"name":"DPDK","repo":"https://github.com/DPDK/dpdk","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":25,"name":"iperf3","repo":"https://github.com/esnet/iperf","license":"BSD","status":"native-added"},
    {"n":26,"name":"MTR","repo":"https://github.com/traviscross/mtr","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":27,"name":"Masscan","repo":"https://github.com/robertdavidgraham/masscan","license":"AGPL-3.0","status":"native-added"},
    {"n":28,"name":"ZMap","repo":"https://github.com/zmap/zmap","license":"Apache-2.0","status":"native-added"},
    {"n":29,"name":"Bettercap","repo":"https://github.com/bettercap/bettercap","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":30,"name":"Aircrack-ng","repo":"https://github.com/aircrack-ng/aircrack-ng","license":"GPL-2.0","status":"native-added"},
    {"n":31,"name":"Kismet","repo":"https://github.com/kismetwireless/kismet","license":"GPL-2.0","status":"native-added"},
    {"n":32,"name":"ntopng","repo":"https://github.com/ntop/ntopng","license":"GPL-3.0","status":"native-added"},
    {"n":33,"name":"Headscale","repo":"https://github.com/juanfont/headscale","license":"BSD-3-Clause","status":"already-integrated","existing":"brain/headscale_integration.py"},
    {"n":34,"name":"Nebula","repo":"https://github.com/slackhq/nebula","license":"MIT","status":"already-integrated","existing":"brain/nebula_integration.py"},
    {"n":35,"name":"ZeroTier","repo":"https://github.com/zerotier/ZeroTierOne","license":"NOASSERTION (no LICENSE file found)","status":"already-integrated","existing":"brain/zerotier_integration.py"},
    {"n":36,"name":"Netmaker","repo":"https://github.com/gravitl/netmaker","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":37,"name":"Firezone","repo":"https://github.com/firezone/firezone","license":"Apache-2.0","status":"native-added"},
    {"n":38,"name":"Pritunl","repo":"https://github.com/pritunl/pritunl","license":"Pritunl license summary","status":"native-added"},
    {"n":39,"name":"OpenVPN","repo":"https://github.com/OpenVPN/openvpn","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":40,"name":"wg-easy","repo":"https://github.com/wg-easy/wg-easy","license":"AGPL-3.0","status":"native-added"},
]

def _ok(**kw): d={"ok":True}; d.update(kw); return d
def _err(msg, **kw): d={"ok":False,"error":str(msg)}; d.update(kw); return d

def status():
    return _ok(wave="21-40", verified=VERIFIED, repos=REPOS,
               counts={"total":len(REPOS),
                       "already_integrated":sum(1 for r in REPOS if r["status"]=="already-integrated"),
                       "native_added":sum(1 for r in REPOS if r["status"]=="native-added")})


# ---------------- Open vSwitch ----------------

def ovs_spec(bridge: str = "", op: str = "list") -> dict:
    bridge=(bridge or "").strip()
    op=(op or "list").strip().lower()
    if op not in ("list","add-br","del-br","show"):
        op="list"
    return _ok(repo="openvswitch/ovs", license="Apache-2.0", engine="native-ovs",
               op=op, bridge=bridge[:100],
               steps=["ovs_vsctl","parse_bridge","configure_port","return_state"],
               note="Open vSwitch spec scaffold; no upstream code copied.")


# ---------------- FRRouting ----------------

def frr_spec(daemon: str = "", op: str = "show") -> dict:
    daemon=(daemon or "").strip()
    op=(op or "show").strip().lower()
    if op not in ("show","reload","restart","status"):
        op="show"
    return _ok(repo="FRRouting/frr", license="NOASSERTION (no LICENSE file found)", engine="native-frr",
               op=op, daemon=daemon[:100],
               steps=["vtysh_connect","run_show","parse_output","return_table"],
               note="FRRouting spec scaffold; upstream code not copied due to missing license file.")


# ---------------- FD.io VPP ----------------

def vpp_spec(interface: str = "", op: str = "show") -> dict:
    interface=(interface or "").strip()
    op=(op or "show").strip().lower()
    if op not in ("show","create","delete","ping"):
        op="show"
    return _ok(repo="FDio/vpp", license="Apache-2.0", engine="native-vpp",
               op=op, interface=interface[:100],
               steps=["vpp_connect","run_cli","parse_reply","return_result"],
               note="VPP spec scaffold; no upstream code copied.")


# ---------------- DPDK ----------------

def dpdk_spec(port: str = "", op: str = "list") -> dict:
    port=(port or "").strip()
    op=(op or "list").strip().lower()
    if op not in ("list","bind","unbind","status"):
        op="list"
    return _ok(repo="DPDK/dpdk", license="NOASSERTION (no LICENSE file found)", engine="native-dpdk",
               op=op, port=port[:100],
               steps=["dpdk_devbind","list_nics","bind_driver","return_status"],
               note="DPDK spec scaffold; upstream code not copied due to missing license file.")


# ---------------- iperf3 ----------------

def iperf3_spec(server: str = "", op: str = "client") -> dict:
    server=(server or "").strip()
    op=(op or "client").strip().lower()
    if op not in ("client","server","udp","bidir"):
        op="client"
    return _ok(repo="esnet/iperf", license="BSD", engine="native-iperf3",
               op=op, server=server[:200],
               steps=["iperf3_connect","run_test","parse_bandwidth","return_result"],
               note="iperf3 network-throughput spec scaffold; no upstream code copied.")


# ---------------- MTR ----------------

def mtr_spec(host: str = "", op: str = "report") -> dict:
    host=(host or "").strip()
    op=(op or "report").strip().lower()
    if op not in ("report","report-wide","lookup","ping"):
        op="report"
    return _ok(repo="traviscross/mtr", license="NOASSERTION (no LICENSE file found)", engine="native-mtr",
               op=op, host=host[:200],
               steps=["mtr_connect","trace_route","parse_hops","return_report"],
               note="MTR spec scaffold; upstream code not copied due to missing license file.")


# ---------------- Masscan ----------------

def masscan_spec(targets: str = "", op: str = "scan") -> dict:
    targets=(targets or "").strip()
    op=(op or "scan").strip().lower()
    if op not in ("scan","scan-top-ports","banner","exclude"):
        op="scan"
    return _ok(repo="robertdavidgraham/masscan", license="AGPL-3.0", engine="native-masscan",
               op=op, targets=targets[:200],
               steps=["masscan_run","parse_open_ports","return_results"],
               note="Masscan spec scaffold; no upstream code copied.")


# ---------------- ZMap ----------------

def zmap_spec(targets: str = "", op: str = "scan") -> dict:
    targets=(targets or "").strip()
    op=(op or "scan").strip().lower()
    if op not in ("scan","probe","metadata","exclude"):
        op="scan"
    return _ok(repo="zmap/zmap", license="Apache-2.0", engine="native-zmap",
               op=op, targets=targets[:200],
               steps=["zmap_run","parse_response","return_table"],
               note="ZMap spec scaffold; no upstream code copied.")


# ---------------- Bettercap ----------------

def bettercap_spec(caplet: str = "", op: str = "run") -> dict:
    caplet=(caplet or "").strip()
    op=(op or "run").strip().lower()
    if op not in ("run","eval","set","clear"):
        op="run"
    return _ok(repo="bettercap/bettercap", license="NOASSERTION (no LICENSE file found)", engine="native-bettercap",
               op=op, caplet=caplet[:200],
               steps=["bettercap_start","load_caplet","run_module","return_events"],
               note="Bettercap spec scaffold; upstream code not copied due to missing license file.")


# ---------------- Aircrack-ng ----------------

def aircrack_spec(interface: str = "", op: str = "airmon") -> dict:
    interface=(interface or "").strip()
    op=(op or "airmon").strip().lower()
    if op not in ("airmon","airodump","aireplay","aircrack"):
        op="airmon"
    return _ok(repo="aircrack-ng/aircrack-ng", license="GPL-2.0", engine="native-aircrack",
               op=op, interface=interface[:100],
               steps=["airmon_start","capture_packets","inject","crack"],
               note="Aircrack-ng spec scaffold; no upstream code copied.")


# ---------------- Kismet ----------------

def kismet_spec(source: str = "", op: str = "capture") -> dict:
    source=(source or "").strip()
    op=(op or "capture").strip().lower()
    if op not in ("capture","scan","export","listen"):
        op="capture"
    return _ok(repo="kismetwireless/kismet", license="GPL-2.0", engine="native-kismet",
               op=op, source=source[:100],
               steps=["kismet_start","tune_channel","capture_frames","write_log"],
               note="Kismet spec scaffold; no upstream code copied.")


# ---------------- ntopng ----------------

def ntopng_spec(interface: str = "", op: str = "overview") -> dict:
    interface=(interface or "").strip()
    op=(op or "overview").strip().lower()
    if op not in ("overview","hosts","flows","alerts"):
        op="overview"
    return _ok(repo="ntop/ntopng", license="GPL-3.0", engine="native-ntopng",
               op=op, interface=interface[:100],
               steps=["ntopng_connect","fetch_overview","parse_hosts","return_json"],
               note="ntopng spec scaffold; no upstream code copied.")


# ---------------- Netmaker ----------------

def netmaker_spec(network: str = "", op: str = "list") -> dict:
    network=(network or "").strip()
    op=(op or "list").strip().lower()
    if op not in ("list","create","peer","acl"):
        op="list"
    return _ok(repo="gravitl/netmaker", license="NOASSERTION (no LICENSE file found)", engine="native-netmaker",
               op=op, network=network[:100],
               steps=["netmaker_api","auth","list_networks","return_json"],
               note="Netmaker spec scaffold; upstream code not copied due to missing license file.")


# ---------------- Firezone ----------------

def firezone_spec(rule: str = "", op: str = "list") -> dict:
    rule=(rule or "").strip()
    op=(op or "list").strip().lower()
    if op not in ("list","add","update","delete"):
        op="list"
    return _ok(repo="firezone/firezone", license="Apache-2.0", engine="native-firezone",
               op=op, rule=rule[:200],
               steps=["firezone_api","auth","list_rules","return_json"],
               note="Firezone spec scaffold; no upstream code copied.")


# ---------------- Pritunl ----------------

def pritunl_spec(server: str = "", op: str = "list") -> dict:
    server=(server or "").strip()
    op=(op or "list").strip().lower()
    if op not in ("list","add","connect","disconnect"):
        op="list"
    return _ok(repo="pritunl/pritunl", license="Pritunl license summary", engine="native-pritunl",
               op=op, server=server[:200],
               steps=["pritunl_api","auth","list_servers","return_json"],
               note="Pritunl spec scaffold; no upstream code copied.")


# ---------------- OpenVPN ----------------

def openvpn_spec(config: str = "", op: str = "status") -> dict:
    config=(config or "").strip()
    op=(op or "status").strip().lower()
    if op not in ("status","start","stop","connect","disconnect"):
        op="status"
    return _ok(repo="OpenVPN/openvpn", license="NOASSERTION (no LICENSE file found)", engine="native-openvpn",
               op=op, config=config[:200],
               steps=["openvpn_connect","load_config","tunnel_up","return_status"],
               note="OpenVPN spec scaffold; upstream code not copied due to missing license file.")


# ---------------- wg-easy ----------------

def wgeasy_spec(peer: str = "", op: str = "list") -> dict:
    peer=(peer or "").strip()
    op=(op or "list").strip().lower()
    if op not in ("list","add","remove","update"):
        op="list"
    return _ok(repo="wg-easy/wg-easy", license="AGPL-3.0", engine="native-wgeasy",
               op=op, peer=peer[:100],
               steps=["wg_easy_api","auth","list_peers","return_json"],
               note="wg-easy spec scaffold; no upstream code copied.")


# ---------------- Tool dispatch ----------------

def tool_wave_21_40(op="status", **kw):
    op=(op or "status").lower()
    if op in ("status","list","verify","info"): return status()
    return _err("unknown op", ops=["status"])

def tool_openvswitch(op="status", bridge="", op2="list", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Open vSwitch", repo="openvswitch/ovs", license="Apache-2.0", ops=["status","spec"], verified=VERIFIED)
    return ovs_spec(bridge=bridge, op=op2)

def tool_frr(op="status", daemon="", op2="show", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="FRRouting", repo="FRRouting/frr",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return frr_spec(daemon=daemon, op=op2)

def tool_vpp(op="status", interface="", op2="show", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="FD.io VPP", repo="FDio/vpp", license="Apache-2.0", ops=["status","spec"], verified=VERIFIED)
    return vpp_spec(interface=interface, op=op2)

def tool_dpdk(op="status", port="", op2="list", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="DPDK", repo="DPDK/dpdk",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return dpdk_spec(port=port, op=op2)

def tool_iperf3(op="status", server="", op2="client", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="iperf3", repo="esnet/iperf", license="BSD", ops=["status","spec"], verified=VERIFIED)
    return iperf3_spec(server=server, op=op2)

def tool_mtr(op="status", host="", op2="report", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="MTR", repo="traviscross/mtr",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return mtr_spec(host=host, op=op2)

def tool_masscan(op="status", targets="", op2="scan", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Masscan", repo="robertdavidgraham/masscan", license="AGPL-3.0", ops=["status","spec"], verified=VERIFIED)
    return masscan_spec(targets=targets, op=op2)

def tool_zmap(op="status", targets="", op2="scan", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="ZMap", repo="zmap/zmap", license="Apache-2.0", ops=["status","spec"], verified=VERIFIED)
    return zmap_spec(targets=targets, op=op2)

def tool_bettercap(op="status", caplet="", op2="run", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Bettercap", repo="bettercap/bettercap",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return bettercap_spec(caplet=caplet, op=op2)

def tool_aircrack(op="status", interface="", op2="airmon", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Aircrack-ng", repo="aircrack-ng/aircrack-ng", license="GPL-2.0", ops=["status","spec"], verified=VERIFIED)
    return aircrack_spec(interface=interface, op=op2)

def tool_kismet(op="status", source="", op2="capture", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Kismet", repo="kismetwireless/kismet", license="GPL-2.0", ops=["status","spec"], verified=VERIFIED)
    return kismet_spec(source=source, op=op2)

def tool_ntopng(op="status", interface="", op2="overview", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="ntopng", repo="ntop/ntopng", license="GPL-3.0", ops=["status","spec"], verified=VERIFIED)
    return ntopng_spec(interface=interface, op=op2)

def tool_netmaker(op="status", network="", op2="list", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Netmaker", repo="gravitl/netmaker",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return netmaker_spec(network=network, op=op2)

def tool_firezone(op="status", rule="", op2="list", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Firezone", repo="firezone/firezone", license="Apache-2.0", ops=["status","spec"], verified=VERIFIED)
    return firezone_spec(rule=rule, op=op2)

def tool_pritunl(op="status", server="", op2="list", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Pritunl", repo="pritunl/pritunl",
                   license="Pritunl license summary", ops=["status","spec"], verified=VERIFIED)
    return pritunl_spec(server=server, op=op2)

def tool_openvpn(op="status", config="", op2="status", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="OpenVPN", repo="OpenVPN/openvpn",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return openvpn_spec(config=config, op=op2)

def tool_wgeasy(op="status", peer="", op2="list", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="wg-easy", repo="wg-easy/wg-easy", license="AGPL-3.0", ops=["status","spec"], verified=VERIFIED)
    return wgeasy_spec(peer=peer, op=op2)
