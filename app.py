import subprocess
import ctypes
import os
import time
import threading
import requests
from flask import Flask, request, jsonify
import secrets
import psutil

app = Flask(__name__)

SECRET_TOKEN = "c5e4dcd98f6b4ec6322e1f964848884f0f943022a3dc9233f316ef02581972c4"

WALLPAPER_PATH = r"C:\walpeper\windows-11-dark-mode-aa.jpg"

APPS = {
    "vscode": r"C:\Users\ehsan.w\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Visual Studio Code",
    "spotify": r"C:\Users\ehsan.w\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\hddify",
    "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "notepad": "notepad.exe"
}

PHONE_WEBHOOK_URL = "c5e4dcd98f6b4ec6322e1f964848884f0f943022a3dc9233f316ef02581972c4"


# =========================
# AUTH
# =========================
def check_auth(req):
    token = req.headers.get("X-Auth-Token", "")
    print("RECEIVED:", repr(token))
    print("EXPECTED:", repr(SECRET_TOKEN))
    return token == SECRET_TOKEN
    token = req.headers.get("X-Auth-Token", "")
    return secrets.compare_digest(token, SECRET_TOKEN)


# =========================
# SYSTEM STATE
# =========================
def is_locked():
    """Check if Windows is locked (simple heuristic)"""
    return ctypes.windll.user32.GetForegroundWindow() == 0


def wait_until_unlocked():
    while is_locked():
        time.sleep(2)


# =========================
# WALLPAPER
# =========================
def set_wallpaper():
    if os.path.exists(WALLPAPER_PATH):
        ctypes.windll.user32.SystemParametersInfoW(20, 0, WALLPAPER_PATH, 3)


# =========================
# OPEN APPS
# =========================
def open_apps():
    for name, path in APPS.items():
        try:
            subprocess.Popen(path)
        except Exception:
            pass


# =========================
# BLUETOOTH CHECK (basic)
# =========================
def bluetooth_audio_connected():
    try:
        # ساده‌ترین روش: بررسی دستگاه‌های صوتی active
        import wmi
        c = wmi.WMI()
        for device in c.Win32_SoundDevice():
            if "Bluetooth" in device.Name:
                return True
        return False
    except:
        return False


# =========================
# PLAY MUSIC
# =========================
def play_music():
    if bluetooth_audio_connected():
        subprocess.Popen(["spotify"])
        return "music_started"
    return "no_bluetooth"


# =========================
# PHONE NOTIFICATION
# =========================
def notify_phone():
    try:
        requests.post(PHONE_WEBHOOK_URL, json={
            "message": "برو شروع به کار کن موفق باشی 🚀"
        })
    except:
        pass


# =========================
# MAIN ROUTINE
# =========================
def run_routine():
    wait_until_unlocked()

    set_wallpaper()
    open_apps()
    play_music()

    notify_phone()


# =========================
# API
# =========================
@app.route("/nfc-trigger", methods=["POST"])
def trigger():

    if not check_auth(request):
        return jsonify({"status": "unauthorized"}), 401

    threading.Thread(target=run_routine, daemon=True).start()

    return jsonify({
        "status": "accepted",
        "message": "routine started"
    }), 202


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5005, debug=False)