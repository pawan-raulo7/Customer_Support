import socket
import sys
import os
from dotenv import load_dotenv

load_dotenv()

def debug_host(host, port=5432):
    print(f"\n🔍 Diagnosing host: {host} (port: {port})")
    
    # 1. Basic IP Resolution
    try:
        ip = socket.gethostbyname(host)
        print(f"✅ Basic resolution: {host} -> {ip}")
    except socket.gaierror as e:
        print(f"❌ Basic resolution failed: {e}")

    # 2. Detailed Address Info (v4/v6)
    try:
        infos = socket.getaddrinfo(host, port)
        print(f"✅ getaddrinfo successful ({len(infos)} entries)")
        for i, (family, socktype, proto, canonname, sockaddr) in enumerate(infos):
            fam_str = "IPv4" if family == socket.AF_INET else "IPv6" if family == socket.AF_INET6 else family
            print(f"   [{i}] Family: {fam_str}, Address: {sockaddr}")
    except Exception as e:
        print(f"❌ Detailed resolution failed: {e}")

if __name__ == "__main__":
    # Priority: Command line arg -> Env variable -> Default
    target_host = sys.argv[1] if len(sys.argv) > 1 else os.getenv("DB_HOST", "localhost")
    
    if target_host == "localhost" and len(sys.argv) == 1:
        print("Note: No host provided. Testing localhost. Usage: python debug_dns.py <hostname>")
        
    debug_host(target_host)

