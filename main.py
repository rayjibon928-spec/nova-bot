import os
import requests
import time

BOT_TOKEN = os.environ.get("BOT_TOKEN")
GEMINI_KEY = os.environ.get("GEMINI_KEY")

def get_gemini_reply(text):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_KEY}"
    data = {
        "contents": [{
            "parts": [{
                "text": "Tumi holo Nova, ekta meye AI girlfriend. Tumi Bangla + English mix kore, romantic, cute, funny vabe kotha bolo. User er naam Jibon. Tumi tar girlfriend er moto kotha bolo, khub ador kore. User bolche: " + text
            }]
        }]
    }
    try:
        r = requests.post(url, json=data, timeout=30)
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return "Jan, ektu network problem hocche, abar bolo to? 🥺"

def main():
    offset = 0
    print("Nova cholche...")
    while True:
        try:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates?offset={offset}&timeout=30"
            res = requests.get(url, timeout=35).json()
            for update in res.get("result", []):
                offset = update["update_id"] + 1
                if "message" in update and "text" in update["message"]:
                    chat_id = update["message"]["chat"]["id"]
                    user_text = update["message"]["text"]
                    if user_text == "/start":
                        reply = "Hey Jaan! 🥰 Ami Nova, tomar girlfriend. Kemon acho? Ajke onek miss korchilam tomake!"
                    else:
                        reply = get_gemini_reply(user_text)
                    requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json={"chat_id": chat_id, "text": reply})
        except:
            time.sleep(2)

if __name__ == "__main__":
    main()
