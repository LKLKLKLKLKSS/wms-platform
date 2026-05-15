# -*- coding: utf-8 -*-
"""
PulseWMS 一鍵啟動器（純 Python，避免 .bat 編碼/行尾問題）
功能：
  1. 自動安裝缺少的套件
  2. 抓區網 IP 並顯示給使用者
  3. 啟動 uvicorn 伺服器
"""
import os
import sys
import socket
import subprocess

REQUIRED = ["fastapi", "uvicorn", "sqlalchemy", "pydantic", "aiofiles"]


def banner(msg):
    print("\n" + "=" * 56)
    print("  " + msg)
    print("=" * 56)


def ensure_packages():
    banner("步驟 1/3：檢查並安裝套件")
    missing = []
    for pkg in REQUIRED:
        try:
            __import__(pkg)
            print(f"  [OK]  {pkg}")
        except ImportError:
            missing.append(pkg)
            print(f"  [缺]  {pkg}")

    if missing:
        print(f"\n安裝缺少的套件：{', '.join(missing)}")
        try:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", *missing]
            )
        except subprocess.CalledProcessError as e:
            print(f"\n[X] 安裝失敗：{e}")
            print("    請手動執行：")
            print(f"    {sys.executable} -m pip install -r requirements.txt")
            input("\n按 Enter 結束...")
            sys.exit(1)


def get_lan_ips():
    """抓出機器所有非迴環的 IPv4"""
    ips = []
    try:
        # 用連 UDP 的方式取得對外 IP（不會真的送封包）
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ips.append(s.getsockname()[0])
        s.close()
    except Exception:
        pass

    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            ip = info[4][0]
            if ip and not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except Exception:
        pass
    return ips


def show_urls():
    banner("步驟 2/3：連線資訊")
    print("\n  電腦本機開啟：   http://127.0.0.1:8000/")
    ips = get_lan_ips()
    if ips:
        for ip in ips:
            print(f"  手機（同 Wi-Fi）：http://{ip}:8000/")
            print(f"     掃碼頁面：    http://{ip}:8000/mobile.html")
    else:
        print("  [!] 抓不到區網 IP，請執行 ipconfig 自行確認")
    print("\n  提醒：")
    print("   - 手機需與電腦連到同一個 Wi-Fi")
    print("   - 若手機連不上，請看 firewall_setup.txt 放行 8000 port")
    print("   - 結束伺服器請按 Ctrl+C，或直接關閉此視窗")


def start_uvicorn():
    banner("步驟 3/3：啟動伺服器")
    print("\n等候 uvicorn 啟動訊息...\n")
    # 切到 backend 目錄
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # 雙擊執行不需要 reload
    )


if __name__ == "__main__":
    try:
        ensure_packages()
        show_urls()
        start_uvicorn()
    except KeyboardInterrupt:
        print("\n\n伺服器已停止。")
    except Exception as e:
        print(f"\n\n[X] 發生未預期錯誤：{type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        input("\n按 Enter 結束...")
