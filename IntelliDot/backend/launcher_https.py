# -*- coding: utf-8 -*-
"""
PulseWMS HTTPS 啟動器（自簽憑證模式）
專門解決手機相機需要 HTTPS 才能啟用的問題

第一次連線時瀏覽器會跳「不安全」警告（因為是自簽憑證），
點「進階 → 繼續前往」即可，手機就能用相機掃 QR Code。
"""
import os
import sys
import socket
import subprocess
import ipaddress
from pathlib import Path

REQUIRED = ["fastapi", "uvicorn", "sqlalchemy", "pydantic", "aiofiles", "cryptography"]
HTTPS_PORT = 8443
CERT_FILE = "wms_cert.pem"
KEY_FILE = "wms_key.pem"


def banner(msg):
    print("\n" + "=" * 60)
    print("  " + msg)
    print("=" * 60)


def ensure_packages():
    banner("步驟 1/4：檢查套件")
    missing = []
    name_map = {"cryptography": "cryptography"}
    for pkg in REQUIRED:
        try:
            __import__(pkg)
            print(f"  [OK]  {pkg}")
        except ImportError:
            missing.append(name_map.get(pkg, pkg))
            print(f"  [缺]  {pkg}")
    if missing:
        print(f"\n安裝缺少的套件：{', '.join(missing)}")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", *missing])
        except subprocess.CalledProcessError as e:
            print(f"\n[X] 安裝失敗：{e}")
            input("按 Enter 結束...")
            sys.exit(1)


def get_lan_ips():
    """抓出所有非迴環的 IPv4"""
    ips = []
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ips.append(s.getsockname()[0])
        s.close()
    except Exception:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if ip and not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except Exception:
        pass
    return ips


def generate_cert(cert_path: Path, key_path: Path, lan_ips):
    """產生自簽 SSL 憑證，把 localhost、127.0.0.1、所有區網 IP 都加入 SAN"""
    from cryptography import x509
    from cryptography.x509.oid import NameOID
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    import datetime

    print("  產生 RSA 2048 位元金鑰...")
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "TW"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "PulseWMS"),
        x509.NameAttribute(NameOID.COMMON_NAME, "PulseWMS Local"),
    ])

    # Subject Alternative Names：要把所有可能用來連的網址都列上
    san_list = [
        x509.DNSName("localhost"),
        x509.IPAddress(ipaddress.IPv4Address("127.0.0.1")),
    ]
    for ip in lan_ips:
        try:
            san_list.append(x509.IPAddress(ipaddress.IPv4Address(ip)))
            print(f"  加入 SAN：{ip}")
        except Exception:
            pass

    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.datetime.utcnow() - datetime.timedelta(days=1))
        .not_valid_after(datetime.datetime.utcnow() + datetime.timedelta(days=825))
        .add_extension(x509.SubjectAlternativeName(san_list), critical=False)
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .sign(key, hashes.SHA256())
    )

    with open(key_path, "wb") as f:
        f.write(key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        ))
    with open(cert_path, "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))


def ensure_cert(lan_ips):
    banner("步驟 2/4：檢查 SSL 憑證")
    backend_dir = Path(__file__).resolve().parent
    cert_path = backend_dir / CERT_FILE
    key_path = backend_dir / KEY_FILE
    if cert_path.exists() and key_path.exists():
        print(f"  [OK] 已有憑證：{cert_path.name}")
        # 若 LAN IP 變了，提示
        print("  （若您換了 Wi-Fi 或 IP 改變，請刪掉這兩個檔重新啟動以重新產生）")
    else:
        print("  尚未產生憑證，現在自動產生...")
        generate_cert(cert_path, key_path, lan_ips)
        print(f"  [OK] 憑證已產生：{cert_path.name}")
    return cert_path, key_path


def show_urls(lan_ips):
    banner("步驟 3/4：連線資訊（HTTPS）")
    print(f"\n  本機開啟：     https://127.0.0.1:{HTTPS_PORT}/")
    if lan_ips:
        for ip in lan_ips:
            print(f"  手機（Wi-Fi）：https://{ip}:{HTTPS_PORT}/")
            print(f"     掃碼頁面：   https://{ip}:{HTTPS_PORT}/mobile.html")
    print("\n  ────────────────────────────────────────────────")
    print("  ★ 第一次連線會跳「您的連線不是私人連線」警告")
    print("    這是自簽憑證的正常現象，請依下方步驟通過：")
    print("    ")
    print("    Chrome / Edge：")
    print("      點「進階」→「繼續前往（不安全）」")
    print("    ")
    print("    iOS Safari：")
    print("      點「顯示詳細資訊」→「瀏覽此網站」→「瀏覽網站」")
    print("    ")
    print("  ★ 通過警告後就能使用相機掃 QR Code")
    print("  ★ 結束伺服器請按 Ctrl+C")
    print("  ────────────────────────────────────────────────")


def start_uvicorn(cert_path, key_path):
    banner("步驟 4/4：啟動 HTTPS 伺服器")
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=HTTPS_PORT,
        ssl_keyfile=str(key_path),
        ssl_certfile=str(cert_path),
        reload=False,
    )


if __name__ == "__main__":
    try:
        ensure_packages()
        lan_ips = get_lan_ips()
        cert_path, key_path = ensure_cert(lan_ips)
        show_urls(lan_ips)
        start_uvicorn(cert_path, key_path)
    except KeyboardInterrupt:
        print("\n\n伺服器已停止。")
    except Exception as e:
        print(f"\n\n[X] 未預期錯誤：{type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        input("\n按 Enter 結束...")
