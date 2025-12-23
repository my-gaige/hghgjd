import telebot
import json
import random
import requests
import schedule
import threading
import time
from datetime import datetime
from config import TOKEN, WEATHER_API_KEY

bot = telebot.TeleBot(TOKEN)
authorized = {}

# ---------- АВТОРИЗАЦИЯ ----------
@bot.message_handler(commands=['start'])
def auth_user(message):
    bot.send_message(message.chat.id, "Введите логин:")
    bot.register_next_step_handler(message, check_login)

def check_login(message):
    login = message.text
    bot.send_message(message.chat.id, "Введите пароль:")
    bot.register_next_step_handler(message, check_password, login)

def check_password(message, login):
    with open("users.json", encoding="utf-8") as f:
        users = json.load(f)

    if login in users and users[login] == message.text:
        authorized[message.chat.id] = True
        bot.send_message(message.chat.id, "✅ Авторизация успешна. /help")
    else:
        bot.send_message(message.chat.id, "❌ Неверные данные")

def is_auth(message):
    return authorized.get(message.chat.id, False)

# ---------- КОНТАКТЫ ----------
@bot.message_handler(commands=['add_contact'])
def add_contact(message):
    if not is_auth(message):
        return
    bot.send_message(message.chat.id, "Введите ФИО:")
    bot.register_next_step_handler(message, save_name)

def save_name(message):
    name = message.text
    bot.send_message(message.chat.id, "Введите номер телефона:")
    bot.register_next_step_handler(message, save_phone, name)

def save_phone(message, name):
    phone = message.text
    try:
        with open("contacts.json", encoding="utf-8") as f:
            contacts = json.load(f)
    except:
        contacts = []

    contacts.append({"name": name, "phone": phone})
    with open("contacts.json", "w", encoding="utf-8") as f:
        json.dump(contacts, f, ensure_ascii=False, indent=2)

    bot.send_message(message.chat.id, "📇 Контакт добавлен")

@bot.message_handler(commands=['contacts'])
def show_contacts(message):
    if not is_auth(message):
        return
    with open("contacts.json", encoding="utf-8") as f:
        contacts = json.load(f)

    if not contacts:
        bot.send_message(message.chat.id, "Контактов нет")
        return

    text = "\n".join([f"{c['name']} — {c['phone']}" for c in contacts])
    bot.send_message(message.chat.id, text)

# ---------- ПОГОДА ----------
@bot.message_handler(commands=['weather'])
def weather(message):
    if not is_auth(message):
        return
    bot.send_message(message.chat.id, "Введите город:")
    bot.register_next_step_handler(message, weather_forecast)

def weather_forecast(message):
    city = message.text
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric&lang=ru"
    r = requests.get(url).json()

    if "main" in r:
        bot.send_message(
            message.chat.id,
            f"🌡 {r['main']['temp']}°C\n"
            f"💧 Влажность: {r['main']['humidity']}%\n"
            f"☁ {r['weather'][0]['description']}"
        )
    else:
        bot.send_message(message.chat.id, "Город не найден")

# НАПОМИНАНИЯ
def reminder_system():
    while True:
        schedule.run_pending()
        time.sleep(1)

@bot.message_handler(commands=['remind'])
def reminder(message):
    if not is_auth(message):
        return
    bot.send_message(message.chat.id, "Текст напоминания:")
    bot.register_next_step_handler(message, reminder_time)

def reminder_time(message):
    text = message.text
    bot.send_message(message.chat.id, "Время (HH:MM):")
    bot.register_next_step_handler(message, reminder_save, text)

def reminder_save(message, text):
    schedule.every().day.at(message.text).do(
        lambda: bot.send_message(message.chat.id, f"⏰ {text}")
    )
    bot.send_message(message.chat.id, "Напоминание установлено")

#ИГРА
@bot.message_handler(commands=['game'])
def play_game(message):
    if not is_auth(message):
        return
    number = random.randint(1, 10)
    bot.send_message(message.chat.id, "Угадай число от 1 до 10")
    bot.
    register_next_step_handler(message, check_game, number)

def check_game(message, number):
    if message.text.isdigit() and int(message.text) == number:
        bot.send_message(message.chat.id, "🎉 Угадал!")
    else:
        bot.send_message(message.chat.id, f"❌ Было {number}")

# МЕМ
@bot.message_handler(commands=['meme'])
def send_random_meme(message):
    if not is_auth(message):
        return
    path = f"memes/{random.choice(['meme1.jpg', 'meme2.jpg'])}"
    with open(path, "rb") as img:
        bot.send_photo(message.chat.id, img)

#КУРСЫ
@bot.message_handler(commands=['rates'])
def currency_rates(message):
    if not is_auth(message):
        return
    r = requests.get("https://www.cbr-xml-daily.ru/daily_json.js").json()
    bot.send_message(
        message.chat.id,
        f"USD: {r['Valute']['USD']['Value']} ₽\n"
        f"EUR: {r['Valute']['EUR']['Value']} ₽"
    )

#HELP
@bot.message_handler(commands=['help'])
def help_cmd(message):
    bot.send_message(
        message.chat.id,
        """
/start — вход
/add_contact — добавить контакт
/contacts — список
/weather — погода
/remind — напоминание
/game — игра
/meme — мем
/rates — курсы валют
"""
    )

threading.Thread(target=reminder_system, daemon=True).start()
bot.polling(non_stop=True)
