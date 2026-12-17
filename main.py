import os, time, requests, threading
from flask import Flask

BOT_TOKEN = os.environ.get("BOT_TOKEN")
# ২টা নামই চেক করবে, যাতে আর নামে ভুল না হয়
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY") or os.environ.get("GEMINI_KEY")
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
    # নতুন মডেল, পুরনোটা বন্ধ হয়ে গেছে
    for model in ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"
            data = {"contents": [{"parts": [{"text": "Tumi holo Nova, ekta meye AI girlfriend. Bangla + English mix kore, romantic, cute, funny vabe kotha bolo. User er naam Jibon. User bolche: " + user_text}]}]}
            r = requests.post(url, json=data, timeout=30)
            print("Model:", model, "Status:", r.status_code)
            if r.status_code == 200:
                return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            print("Gemini Error:", e)
            continue
    return "Jan, ektu network problem hocche, abar bolo to? 🥺"

def main():
    offset = 0
    print("Bot started...")
    while True:
        try:
            resp = requests.get(f"{TELEGRAM_URL}/getUpdates?offset={offset}&timeout=30", timeout=35).json()
            for update in resp.get("result", []):
                offset = update["update_id"] + 1
                msg = update.get("message", {})
                chat_id = msg.get("chat", {}).get("id")
                text = msg.get("text", "")
                if not text or not chat_id:
                    continue
                if text == "/start":
                    reply = "Hey Jaan! 🥰 Ami Nova, tomar girlfriend. Kemon acho? Ajke onek miss korchilam tomake!"
                else:
                    reply = get_ai_reply(text)
                requests.post(f"{TELEGRAM_URL}/sendMessage", json={"chat_id": chat_id, "text": reply})
        except Exception as e:
            print("Loop Error:", e)
            time.sleep(5)

if __name__ == "__main__":
    main()
