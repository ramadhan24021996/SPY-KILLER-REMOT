import socket
import concurrent.futures

def scan_port(ip, port):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.1)
            if s.connect_ex((ip, port)) == 0:
                print(f"FOUND: {port}")
                return port
    except:
        pass
    return None

ip = "100.91.231.33"
print(f"Scanning {ip} for ADB ports...")
with concurrent.futures.ThreadPoolExecutor(max_workers=300) as executor:
    executor.map(lambda p: scan_port(ip, p), range(30000, 45001))
