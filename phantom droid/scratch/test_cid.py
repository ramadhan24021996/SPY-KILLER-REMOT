# -*- coding: utf-8 -*-
"""Audit menyeluruh: Pastikan semua perintah berfungsi optimal"""
import os, re

server_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "server.py")
with open(server_path, 'r', encoding='utf-8') as f:
    src = f.read()

print("=" * 70)
print("AUDIT LENGKAP: SEMUA PERINTAH DI SERVER.PY")
print("=" * 70)

# 1. Ambil bypass list
bypass_match = re.search(r'if not sn and cid not in \[([^\]]+)\]', src)
bypass_list = []
if bypass_match:
    bypass_list = [int(x.strip()) for x in bypass_match.group(1).split(',')]
    print(f"\n[1] BYPASS LIST (bisa jalan TANPA HP): {sorted(bypass_list)}")
    print(f"    Total: {len(bypass_list)} perintah")

# 2. Ambil semua CID dari menu frontend
all_frontend_cids = set()
menu_section = re.findall(r'(\d+):\s*"[^"]+', src)
# Also check from the m dictionary
m_dict_match = re.findall(r'(\d+):\s*\[', src[src.index('m = {'):src.index('}', src.index('m = {') + 500) + 500])
for cid_str in m_dict_match:
    all_frontend_cids.add(int(cid_str))

# 3. Identifikasi semua standalone handler
standalone_handlers = []
for match in re.finditer(r'if cid == (\d+):', src):
    cid_val = int(match.group(1))
    standalone_handlers.append(cid_val)

# 4. Definisi: perintah mana yang SEHARUSNYA bypass (server-side / PC-side)
server_side_cids = {
    1: "List devices (adb devices)",
    2: "Connect WiFi (adb connect)",
    5: "Kill ADB server",
    39: "Stop scrcpy (taskkill di PC)",
    40: "Cek sesi scrcpy (tasklist di PC)",
    80: "ADB TCP/IP mode",
    81: "Reconnect Hub",
    90: "Shadow Mesh (Cloudflare tunnel)",
    91: "Global Mesh Info (Tailscale IP)",
    92: "Server Version",
    97: "Active Tunnel Status",
    99: "Emergency Reset (tutup semua + restart ADB)",
    101: "Spy Link Generate (buat URL)",
    104: "Mass Mode Trigger (delegasi ke frontend)",
    105: "Nuclear Purge (cleanup)",
    106: "LAN Scan Trigger",
    107: "Deep Scan Trigger",
    110: "Passive WiFi Sniffer (netsh wlan di PC)",
    130: "Multi-Fleet Control",
    132: "WebRTC Stream (buat URL)",
}

# Perintah yg HARUS butuh HP
device_required_cids = {
    3: "Disconnect device",
    4: "Device info", 6: "Check connection", 7: "Shell exec", 8: "Logcat", 9: "Reboot",
    10: "Install APK", 11: "Uninstall", 12: "List packages", 13: "Package dump",
    14: "Clear cache", 15: "Force stop", 16: "Launch app", 17: "Backup app", 18: "Batch install",
    19: "Screenshot", 20: "Record 15s", 21: "Burst capture", 22: "Push file", 23: "Pull file",
    24: "List files", 25: "Create folder", 26: "Remove folder", 27: "Backup sdcard",
    37: "Screen Mirror PRO", 38: "Mirror Low Res", 41: "No-Control", 42: "Mirror+Record",
    43: "Sync Display", 46: "Scan WiFi", 47: "Connect SSID", 48: "Set static IP",
    49: "Signal Hub", 50: "WiFi Disable", 51: "Netstat", 52: "Proxy", 53: "Public IP",
    54: "WiFi Settings", 66: "Overlord Protocol",
    70: "Security Scan", 71: "Malware Purge", 72: "Battery", 73: "Memory", 74: "CPU",
    75: "Spy Rear Cam", 76: "Audio Monitor", 77: "Mirror+Audio", 78: "Spy Front Cam",
    82: "Grant Perms", 83: "Check SU", 84: "Thermal", 85: "Dump UI", 86: "Key HOME",
    87: "Key BACK", 88: "Key POWER", 89: "Wake Device",
    93: "System Dump", 94: "Netcfg", 95: "Clean Temp", 96: "SU Role",
    98: "Reload Dash", 100: "Magisk Inject", 102: "Perpetual Link", 103: "Hide Root",
    120: "GPS Radar", 121: "Spy Front Video", 122: "Volume Boost",
    131: "Persistent Backdoor", 133: "Fingerprint Bypass",
}

print(f"\n[2] PERINTAH SERVER-SIDE (harusnya BYPASS):")
all_ok = True
for cid, desc in sorted(server_side_cids.items()):
    status = "OK" if cid in bypass_list else "GAGAL - TERBLOKIR!"
    icon = "  [OK]" if cid in bypass_list else "  [XX]"
    if cid not in bypass_list:
        all_ok = False
    print(f"    {icon} CID #{cid:3d} - {desc} ... {status}")

print(f"\n[3] PERINTAH BUTUH DEVICE (harusnya TIDAK bypass):")
for cid, desc in sorted(device_required_cids.items()):
    if cid in bypass_list:
        print(f"    [!!] CID #{cid:3d} - {desc} ... ADA DI BYPASS (tidak perlu, tapi tidak berbahaya)")
    # else silently OK

# 5. Cek standalone handler punya return
print(f"\n[4] CEK HANDLER STANDALONE (punya return statement):")
standalone_set = set(standalone_handlers)
important_standalone = [17, 18, 19, 20, 24, 27, 39, 40, 42, 43, 66, 77, 90, 91, 92, 97, 99, 101, 110, 120, 121, 130, 131, 132, 133]
for cid in important_standalone:
    if cid in standalone_set:
        # Check if handler has return
        idx = src.index(f'if cid == {cid}:')
        block = src[idx:idx+600]
        has_return = 'return' in block.split(f'if cid ==')[0] if f'if cid ==' in block[15:] else 'return' in block
        icon = "  [OK]" if has_return else "  [XX]"
        if not has_return:
            all_ok = False
        print(f"    {icon} CID #{cid:3d} - Handler ada, return: {'YA' if has_return else 'TIDAK!'}")
    else:
        # Check in m dictionary
        pass

# 6. Cek duplikat CID 90
print(f"\n[5] CEK DUPLIKAT HANDLER:")
for cid_val in standalone_set:
    count = src.count(f'if cid == {cid_val}:')
    if count > 1:
        print(f"    [!!] CID #{cid_val} muncul {count}x sebagai handler standalone (duplikat!)")
        all_ok = False

# 7. Summary
print("\n" + "=" * 70)
if all_ok:
    print("STATUS: SEMUA PERINTAH BERFUNGSI OPTIMAL!")
else:
    print("STATUS: ADA MASALAH YANG PERLU DIPERBAIKI!")
print("=" * 70)
