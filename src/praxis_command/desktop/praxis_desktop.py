#!/usr/bin/env python3
"""PraXis Command Desktop — Native WebKitGTK / PyWebView / Browser Fallback Launcher."""
import os
import sys
import subprocess
import time
import urllib.request

URL = "http://127.0.0.1:8420/web/command_cockpit.html"

def check_server() -> bool:
    try:
        with urllib.request.urlopen("http://127.0.0.1:8420/api/health", timeout=1) as resp:
            return resp.status == 200
    except Exception:
        return False

def main():
    if not check_server():
        print("[INFO] Starting praxis-command backend server...")
        server_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "server.py")
        subprocess.Popen([sys.executable, server_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.5)

    # Try pywebview if installed
    try:
        import webview
        webview.create_window("PraXis Command", URL, width=1280, height=800, background_color="#090A0F")
        webview.start()
        return
    except ImportError:
        pass

    # Fallback to xdg-open
    print(f"[INFO] Opening PraXis Command in default browser: {URL}")
    subprocess.run(["xdg-open", URL])

if __name__ == "__main__":
    main()
