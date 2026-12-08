"""
بوت تيليجرام بسيط - ملف واحد، من غير أي مكتبات خارجية.
التوكن بيتقري من متغير بيئة اسمه BOT_TOKEN، مش مكتوب جوه الكود.
"""

import json
import os
import random
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = os.environ.get("BOT_TOKEN", "").strip()
if not TOKEN:
    raise SystemExit("BOT_TOKEN مش موجود. ضيفه في Environment Variables.")

API = "https://api.telegram.org/bot" + TOKEN + "/"

# عدّل النكت هنا زي ما تحب
JOKES = [
    "مرة واحد ركب أتوبيس... لقى نفسه سايقه.",
    "أصعب حاجة في الدنيا: تفتح الشاي وتلاقي السكر خلص.",
    "الفرق بيني وبين الكمبيوتر؟ الكمبيوتر بيسأل قبل ما يغلط.",
]


def call(method, http_timeout=30, **params):
    data = urllib.parse.urlencode(params).encode()
    request = urllib.request.Request(API + method, data=data)
    try:
        with urllib.request.urlopen(request, timeout=http_timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        # بنطبع رد تيليجرام كامل عشان اللوج يوضح المشكلة
        raise RuntimeError(str(error.code) + " " + error.read().decode("utf-8", "replace"))


def reply(chat_id, text):
    call("sendMessage", chat_id=chat_id, text=text)


def handle_message(message):
    text = (message.get("text") or "").strip()
    chat_id = message["chat"]["id"]
    if text.startswith("/start"):
        name = message.get("from", {}).get("first_name", "")
        reply(chat_id, "أهلاً " + name + " 👋\nابعت أي كلمة وهقولها لك تاني، أو ابعت /joke")
    elif text.startswith("/joke"):
        reply(chat_id, random.choice(JOKES))
    elif text:
        reply(chat_id, text)


def poll():
    offset = None
    while True:
        params = {"timeout": 30}
        if offset is not None:
            params["offset"] = offset
        try:
            result = call("getUpdates", http_timeout=60, **params)
        except Exception as error:
            print("مشكلة في الاتصال:", error)
            time.sleep(3)
            continue
        for update in result.get("result", []):
            offset = update["update_id"] + 1
            message = update.get("message")
            if message:
                try:
                    handle_message(message)
                except Exception as error:
                    print("مشكلة في الرد:", error)


class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *args):
        pass


def serve_health():
    port = int(os.environ.get("PORT", "10000"))
    HTTPServer(("0.0.0.0", port), Health).serve_forever()


if __name__ == "__main__":
    threading.Thread(target=serve_health, daemon=True).start()
    print("البوت بدأ الشغل...")
    poll()
