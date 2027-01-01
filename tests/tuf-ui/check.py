import pathlib
import sys

root = pathlib.Path(__file__).resolve().parents[2]
www = root / "release/src/router/www"
overlay = www / "sysdep/FUNCTION/TUF_UI"
failures = []

def check(name, condition):
    if not condition:
        failures.append(name)

def read(path):
    return path.read_text(errors="replace")

state = read(overlay / "state.js")
check("ark_qoe_support", 'var ark_qoe_support = isSupport("ark_qoe");' in state)
check("adaptiveqos_support", "var adaptiveqos_support = (ark_qoe_support > 0) ? 0 : isSupport(\"adaptive_qos\");" in state)
check("mtk_support", 'var mtk_support = isSupport("mtk") || isSupport("rawifi");' in state)
check("tuf_support", 'var tuf_support = isSupport("tuf");' in state)
check("checkPolicy fields", "data.EULA_read" in state and "data.PP_force_sign" in state and "signPPVersion" in state)
check("checkPolicy old fields", "data.EULA ==" not in state and "data.PP_time" not in state)

menu = read(www / "require/menuTrees/menuTree_TUF.js")
for url in [
    "Advanced_VPNStatus.asp",
    "Advanced_VPNDirector.asp",
    "Advanced_OpenVPNClient_Content.asp",
    "Advanced_WireguardClient_Content.asp",
    "Advanced_Wireless_Survey.asp",
    "QoS_Stats.asp",
    "Main_TrafficMonitor_monthly.asp",
    "Main_TrafficMonitor_settings.asp",
    "Advanced_AiDisk_NFS.asp",
]:
    check("menu " + url, url in menu)

index_style = read(overlay / "index_style.css")
check("divSwitchMenu", "#divSwitchMenu a" in index_style)
check("menu_Sysinfo", ".menu_Sysinfo" in index_style)
check("menu_TencentAcceleration", ".menu_TencentAcceleration" in index_style)

form_style = read(overlay / "form_style.css")
for needle in [".csv_action", "#edit_dhcp_manual_profile", ".confirm-button", "#vulner_table", "#whitelistField", ".chartCanvas", "#tempchartId", ".pop_div_container"]:
    check("form_style " + needle, needle in form_style)

client = read(www / "client_function.js")
check("client_function gate", "tuf_support" in client and "_tuf ? 3333 : 1305" in client)

index = read(overlay / "index.asp")
for needle in ["WWW.NAMECHEAP.COM", "WWW.DNSOMATIC.COM", "copyDdns", "hostname_field", "ip6addr_field", "restart_dnsmasq", "/ajax/extend_custom_icon.json", "ameshRouter_support"]:
    check("index " + needle, needle in index)
check("index external icon", "nw-dlcdnet.asus.com" not in index)

password = read(overlay / "Main_Password.asp")
check("defpass_enable", "defpass_enable" in password)
check("time_zone", "timeZone.js" in password and "restart_time" in password)

tmcal = read(overlay / "tmcal.js")
check("tmcal avg", "h.count ? h.count : updateMaxL" in tmcal)
check("tmcal bridge", 'i == "BRIDGE"' in tmcal)
check("tmcal lacpw", "LACPW1" in tmcal and "bond-slave (WAN" in tmcal)

workflow = read(root / ".github/workflows/github-actions.yml")
check("workflow matrix tuf", '"ui":"tuf"' in workflow)
check("workflow sed", "/^export TUF-AX3000 +=/s/TUF_UI=n/TUF_UI=y/" in workflow)
check("workflow body_path", "release-tuf-ax3000-default/CHANGELOG" in workflow)

if failures:
    print("TUF UI checks failed:")
    for failure in failures:
        print(" - " + failure)
    sys.exit(1)
print("TUF UI checks passed.")
