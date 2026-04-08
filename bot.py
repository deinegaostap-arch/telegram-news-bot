import requests
import time
from datetime import datetime
import telebot

TOKEN = "8628795213:AAFET0_j5JCXzJn7lf1gJ114GVil5vuZtyY"
API_KEY = "f6759ba66c1a4d9:0j77bu0f2f7hail"

bot = telebot.TeleBot(TOKEN)

CHAT_ID = "536264248"

def get_today_news():
    url = f"https://api.tradingeconomics.com/calendar?importance=3&c={API_KEY}"
    data = requests.get(url).json()

    today = datetime.utcnow().date()
    news = []

    for item in data:
        date = datetime.fromisoformat(item['Date'].replace("Z", ""))
        if date.date() == today:
            news.append(item)

    return news

def send_morning_report():
    news = get_today_news()
    message = "📊 High impact news:\n\n"

    for n in news:
        message += f"{n['Time']} - {n['Country']} - {n['Event']}\n"

    bot.send_message(CHAT_ID, message)

def check_releases():
    sent = set()

    while True:
        news = get_today_news()
        now = datetime.utcnow()

        for n in news:
            news_time = datetime.fromisoformat(n['Date'].replace("Z", ""))

            if abs((now - news_time).total_seconds()) < 60:
                key = n['Event']

                if key not in sent:
                    msg = f"""
📢 {n['Event']}
Страна: {n['Country']}

Actual: {n['Actual']}
Forecast: {n['Forecast']}
Previous: {n['Previous']}
"""
                    bot.send_message(CHAT_ID, msg)
                    sent.add(key)

        time.sleep(30)

def scheduler():
    while True:
        now = datetime.utcnow()
        if now.hour == 8 and now.minute == 0:
            send_morning_report()
            time.sleep(60)
        time.sleep(10)

import threading

threading.Thread(target=check_releases).start()
threading.Thread(target=scheduler).start()

bot.infinity_polling()