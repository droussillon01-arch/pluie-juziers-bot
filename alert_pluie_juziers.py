import requests
import time
import os
from datetime import datetime
import pytz
import json

# Charger la config locale
with open("config_pluie.json", "r", encoding="utf-8") as f:
    config = json.load(f)

# Coordonnées Juziers (Yvelines)
LAT = 48.9933
LON = 1.8464

# API KEY OpenWeather (Render → Environment Variables)
API_KEY = os.getenv("OPENWEATHER_API_KEY") or config.get("appid")

# Telegram infos
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or config.get("telegram_bot_token")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID") or config.get("telegram_chat_id")

# Horaires de fonctionnement
START_HOUR = 9      # 09:00
END_HOUR = 21       # 21:00

# Fuseau France
TZ = pytz.timezone("Europe/Paris")


def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": msg}
    requests.post(url, data=data)


def pluie_prevue():
    """
    Retourne True si pluie prévue dans les 2 prochaines heures.
    Utilise l'API OneCall de OpenWeather.
    """
    url = (
        f"https://api.openweathermap.org/data/2.5/forecast?"
        f"lat={LAT}&lon={LON}&appid={API_KEY}&units=metric&lang=fr"
    )

    r = requests.get(url)
    if r.status_code != 200:
        return False

    data = r.json()

    # Analyse des prochaines heures
    for item in data["list"][:3]:  # 3 * 3h = 9h d'anticipation
        weather = item["weather"][0]["main"].lower()
        if "rain" in weather:
            return True

    return False


def is_within_schedule():
    """Vérifie si on est dans la plage 09h–21h."""
    now = datetime.now(TZ).hour
    return START_HOUR <= now < END_HOUR


def main():
    while True:
        if is_within_schedule():
            if pluie_prevue():
                send_telegram("🌧️ Il va pleuvoir à Juziers dans les prochaines heures.")
        else:
            print("⏳ En dehors de la plage horaire, repos…")

        time.sleep(600)  # 10 minutes entre chaque vérification


if __name__ == "__main__":
    main()
