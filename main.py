import os, time, requests, threading
from flask import Flask

BOT_TOKEN = os.environ.get("BOT_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
TELEGRAM_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

app = Flask(__name__)
@app.route('/')
def home():
    return "Bot is alive!"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

threading.Thread(target=run_web, daemon=True).start()

def get_ai_reply(user_text):
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"
        data = {"contents": [{"parts": [{"text": f"Tumi Nova, ekjon funny Bangla bondhu. Short e reply dao. User: {user_text}"}]}]}
        r = requests.post(url, json=data, timeout=20)
        print("Gemini status:", r.status_code, r.text[:200])
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        print("Gemini Error:", e)
        return "Jan, ektu network problem hocche, abar bolo to?"

def main():
    offset = 0
    print("Bot started...")
    while True:
        try:
            resp = requests.get(f"{TELEGRAM_URL}/getUpdates", params={"offset": offset, "timeout": 30}, timeout=35).json()
            for update in resp.get("result", []):
                offset = update["update_id"] + 1
                msg = update.get("message", {})
                chat_id = msg.get("chat", {}).get("id")
                text = msg.get("text", "")
                if not text or not chat_id:
                    continue
                reply = get_ai_reply(text)
                requests.post(f"{TELEGRAM_URL}/sendMessage", json={"chat_id": chat_id, "text": reply}, timeout=20)
        except Exception as e:
            print("Loop Error:", e)
            time.sleep(5)

if __name__ == "__main__":
    main()
