import socket
import concurrent.futures
import subprocess
import os
import re

def get_local_ips():
    try:
        # Get all local IPs using ipconfig
        output = subprocess.check_output("ipconfig", shell=True, text=True)
        ips = re.findall(r"IPv4 Address\. . . . . . . . . . . : ([\d\.]+)", output)
        return [ip for ip in ips if not ip.startswith("127.")]
    except:
        return []

def scan_port(ip, port):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.2)
            if s.connect_ex((ip, port)) == 0:
                return ip
    except:
        pass
    return None

def scan_subnet(subnet_prefix):
    print(f"[*] Scanning subnet: {subnet_prefix}.0/24...")
    found = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
        futures = {executor.submit(scan_port, f"{subnet_prefix}.{i}", 5555): i for i in range(1, 255)}
        for future in concurrent.futures.as_completed(futures):
            res = future.result()
            if res:
                found.append(res)
    return found

def main():
    print("--- 🛡️ SPY KILLER NETWORK RADAR 🛡️ ---")
    local_ips = get_local_ips()
    if not local_ips:
        print("[!] No active network interfaces found.")
        return

    all_found = []
    for ip in local_ips:
        prefix = ".".join(ip.split(".")[:-1])
        found = scan_subnet(prefix)
        all_found.extend(found)

    if all_found:
        print(f"\n[+] SUCCESS! Found {len(all_found)} devices:")
        for res in all_found:
            print(f" -> {res}:5555")
            print(f"[*] Attempting to connect to {res}...")
            subprocess.run(f"adb connect {res}:5555", shell=True)
    else:
        print("\n[-] No ADB devices found on local subnets.")
    
    print("\n[!] Scan finished.")

if __name__ == "__main__":
    main()
