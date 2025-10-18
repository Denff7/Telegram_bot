import json
import telebot
import os
from dotenv import load_dotenv
import requests

# @PY_9_lessons_bot - бот

load_dotenv(".env")
TBOT_TOKEN = os.getenv("TBOT_TOKEN")
bot = telebot.TeleBot(TBOT_TOKEN)

data = requests.get("https://api.monobank.ua/bank/currency")
if data.status_code == 200:
    data = data.json()
elif data.status_code == 404:
  print("Error 404️❗️")
else:
  raise f"Something wrong {data.status_code}"

with open("data.json", "w") as file:
    json.dump(data, file)

list_of_currency = []
converted_currency = []
history_of_converting = []
list_of_operation = []

currency_map = {
    '🇺🇸': (0, '$'),
    '🇪🇺': (1, '€'),
    '🇬🇧': (2, '£'),
    '🇯🇵': (3, '¥'),
    '🇨🇳': (4, '¥'),
    '🇦🇺': (5, 'А$'),
    '🇨🇿': (6, 'Kč'),
    '🇰🇷': (7, '₩'),
    '🇵🇱': (8, 'zł'),
}

def converted_user_currency(user_message):
    for currency in list_of_currency:
        user_currency = float(user_message) / currency
        user_currency = round(user_currency, 2)
        converted_currency.append(user_currency)


def if_list_of_operation_more_than_10(operation_text):
    list_of_operation.append(operation_text)
    if len(list_of_operation) > 10:
        list_of_operation.pop(0)
    return operation_text


for data_values in data:
    data_item = data_values.values()
    data_item = list(data_item)

    # Для Долар США
    if data_item[0] == 840:
        USD_selling = data_item[4]
        list_of_currency.append(USD_selling)

    # Для Євро
    elif data_item[0] == 978 and data_item[1] == 980:
        EUR_selling = data_item[4]
        list_of_currency.append(EUR_selling)

    # Для Фунтів стерлінгів
    elif data_item[0] == 826:
        GBP = data_item[3]
        list_of_currency.append(GBP)

    # Для Японської єни
    elif data_item[0] == 392:
        JPY = data_item[3]
        list_of_currency.append(JPY)

    # Для Юань Женьміньбі
    elif data_item[0] == 156:
        CNY = data_item[3]
        list_of_currency.append(CNY)

    # Для Австралійського долара
    elif data_item[0] == 36:
        AUD = data_item[3]
        list_of_currency.append(AUD)

    # Для Чеської крони
    elif data_item[0] == 203:
        CZK = data_item[3]
        list_of_currency.append(CZK)

    # Для Південнокорейської вони
    elif data_item[0] == 410:
        KRW = data_item[3]
        list_of_currency.append(KRW)

    # Для Злоти
    elif data_item[0] == 985:
        PLN = data_item[3]
        list_of_currency.append(PLN)


# print(converted_currency)

@bot.message_handler(commands=['start', 'help', 'currency', 'convert', 'operation'])
def handle_command(message):
    if message.text == '/start':
        bot.send_message(message.chat.id, """
<b>👋🏻Вас вітає телеграм бот по конвертації валют української гривні в будь-яку із 9 запропонованих валют!</b>

<b>🔎Щоб почати - використайте команду /convert</b>

🙋🏼Щоб дізнатися інформацію як використовувати цей бот - використайте /help

💰Щоб дізнатися, які валюти має цей бот та їх курс - використайте /currency

⏰Щоб подивитись Ваші останні операції - використайте /operation 
""", parse_mode="HTML")
        # Валюту, які Ви можете зустріти в цьому боті:
    elif message.text == '/help':
        bot.send_message(message.chat.id, """
<b>Тут знаходиться інструкція по використанню бота:</b>
1). Введіть суму гривень, яку хочете конвертувати.
2). Вкажіть в яку валюту хочете конвертувати дану суму.
3). Результат конвертованих грошей буде відразу✨
""", parse_mode="HTML")
    elif message.text == '/currency':
        bot.send_message(message.chat.id, f"""
<b>Валюти, які підтримує бот, та їхні курси:</b>
Долар США 🇺🇸 - {list_of_currency[0]}
Євро 🇪🇺 - {list_of_currency[1]}
Фунт стерлінгів 🇬🇧 - {list_of_currency[2]}
Японська єна 🇯🇵 - {list_of_currency[3]}
Юань Женьміньба 🇨🇳 - {list_of_currency[4]}
Австралійський долар 🇦🇺 - {list_of_currency[5]}  
Чеська крона 🇨🇿 - {list_of_currency[6]}
Південнокорейська вона 🇰🇷 - {list_of_currency[7]}
Злотий 🇵🇱 - {list_of_currency[8]}
""", parse_mode="HTML")

    elif message.text == '/convert':

        global waiting_for_amount
        waiting_for_amount = True

        bot.send_message(message.chat.id, "Введіть суму в гривнях, яку хочете конвертувати:")

        print(message.chat.id)
    elif message.text == '/operation':
        if not list_of_operation:
            bot.send_message(message.chat.id, "У вас ще не було операцій❗️")
        else:
            text = "\n".join(list_of_operation[-10:])
            with open("operation.json", "w") as file:
                json.dump(list_of_operation, file)
            bot.send_message(message.chat.id, f'Ваші останні операції:\n{text}')


@bot.message_handler(func=lambda message: True)
def create_keyboard(message):
    global waiting_for_amount
    if waiting_for_amount:
        if not message.text.isdigit():
            bot.send_message(message.chat.id, 'Будь ласка, введіть число❗')
            return
        elif float(message.text) >= 4_960_685_872_297:
            bot.send_message(message.chat.id, 'Занадто велике число (максимум 12 цифр)❗')
            return

        waiting_for_amount = False

    keyboard = telebot.types.InlineKeyboardMarkup()
    button1 = telebot.types.InlineKeyboardButton('🇺🇸', callback_data='🇺🇸')
    button2 = telebot.types.InlineKeyboardButton('🇪🇺', callback_data='🇪🇺')
    button3 = telebot.types.InlineKeyboardButton('🇬🇧', callback_data='🇬🇧')
    button4 = telebot.types.InlineKeyboardButton('🇯🇵', callback_data='🇯🇵')
    button5 = telebot.types.InlineKeyboardButton('🇨🇳', callback_data='🇨🇳')
    button6 = telebot.types.InlineKeyboardButton('🇦🇺', callback_data='🇦🇺')
    button7 = telebot.types.InlineKeyboardButton('🇨🇿', callback_data='🇨🇿')
    button8 = telebot.types.InlineKeyboardButton('🇰🇷', callback_data='🇰🇷')
    button9 = telebot.types.InlineKeyboardButton('🇵🇱', callback_data='🇵🇱')
    # button10 = telebot.types.InlineKeyboardButton('🇺🇦', callback_data='🇺🇦')
    keyboard.add(button1, button2, button3, button4, button5, button6, button7, button8, button9)

    bot.send_message(message.chat.id, 'Виберіть, у яку валюту Ви хочете конвертувати цю суму:', reply_markup=keyboard)

    global user_message
    user_message = message.text

    # 4 960 685 872 297,52

    history_of_converting.append(user_message)
    converted_user_currency(user_message)


def send_currency_conversion(call, symbol, index, currency_sign):
    bot.send_message(
        call.message.chat.id,
        f'Ваша сума {user_message} ₴ за курсом {list_of_currency[index]} {call.data} = {converted_currency[index]}{currency_sign}')
    operation_text = f"{user_message} ₴ 🇺🇦 → {converted_currency[index]}{currency_sign}{call.data}"
    if_list_of_operation_more_than_10(operation_text)


@bot.callback_query_handler(func=lambda call: True)
def handle_button_click(call):
    if call.data in currency_map:
        index, symbol = currency_map[call.data]
        send_currency_conversion(call, call.data, index, symbol)


bot.polling()
