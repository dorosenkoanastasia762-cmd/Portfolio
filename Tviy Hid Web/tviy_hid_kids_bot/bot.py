import os
import time
from datetime import datetime
import requests
import telebot
from telebot import types

from config import BOT_TOKEN
from database import (
    get_user_by_telegram_id,
    create_user,
    create_children_application,
    get_user_applications,
    get_education_programs
)

bot = telebot.TeleBot(BOT_TOKEN)

UPLOAD_FOLDER = "uploads/children"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

temp = {}
active_menu_message = {}


def ack_callback(call):
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


def inline_buttons(buttons):
    markup = types.InlineKeyboardMarkup()
    for text, callback in buttons:
        markup.add(types.InlineKeyboardButton(text, callback_data=callback))
    return markup


def main_menu_button():
    return inline_buttons([
        ("⬅️ Головне меню", "back_main")
    ])


def show_screen(chat_id, text, reply_markup=None, message_id=None):
    """
    Меню самозамінюється тільки в активному повідомленні меню.
    Якщо користувач натиснув стару кнопку після того, як бот уже надіслав
    повідомлення для введення даних, старе повідомлення не редагується —
    бот надсилає новий активний екран.
    """
    if message_id and active_menu_message.get(chat_id) == message_id:
        try:
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text=text,
                reply_markup=reply_markup
            )
            active_menu_message[chat_id] = message_id
            return
        except Exception as error:
            if "message is not modified" in str(error).lower():
                active_menu_message[chat_id] = message_id
                return

    sent = bot.send_message(chat_id, text, reply_markup=reply_markup)
    active_menu_message[chat_id] = sent.message_id
    return sent


def send_step_message(chat_id, text, reply_markup=None):
    """
    Повідомлення, після якого бот очікує введення тексту/фото/файлу.
    Під таким повідомленням завжди є кнопка повернення в головне меню.
    """
    if reply_markup is None:
        reply_markup = main_menu_button()

    sent = bot.send_message(chat_id, text, reply_markup=reply_markup)
    active_menu_message[chat_id] = sent.message_id
    return sent




def freeze_previous_menu(chat_id, message_id, text):
    """
    Прибирає inline-кнопки з попереднього повідомлення меню,
    щоб користувач не міг повторно натискати старі варіанти під час заповнення заявки.
    """
    try:
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=message_id,
            text=text,
            reply_markup=None
        )
        if active_menu_message.get(chat_id) == message_id:
            active_menu_message.pop(chat_id, None)
    except Exception as error:
        error_text = str(error).lower()
        if "message is not modified" in error_text:
            try:
                bot.edit_message_reply_markup(
                    chat_id=chat_id,
                    message_id=message_id,
                    reply_markup=None
                )
            except Exception:
                pass
        else:
            try:
                bot.edit_message_reply_markup(
                    chat_id=chat_id,
                    message_id=message_id,
                    reply_markup=None
                )
            except Exception:
                pass

def handle_start_redirect(message):
    """
    Якщо користувач натиснув /start під час введення даних,
    команда не записується як відповідь у заявку.
    """
    chat_id = message.chat.id
    bot.clear_step_handler_by_chat_id(chat_id)
    temp.pop(chat_id, None)

    user = get_user_by_telegram_id(chat_id)
    if user:
        main_menu(chat_id, active_menu_message.get(chat_id))
        return

    temp[chat_id] = {
        "telegram_id": chat_id,
        "username": message.from_user.username
    }

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add(types.KeyboardButton("📱 Поділитися номером телефону", request_contact=True))

    bot.send_message(
        chat_id,
        "👋 Вітаємо!\n\n"
        "Це бот напряму допомоги дітям.\n\n"
        "Для початку потрібно підтвердити номер телефону в Telegram. Це потрібно, щоб менеджер міг звʼязатися з вами щодо запиту.\n\n"
        "Натисніть кнопку нижче та поділіться номером телефону.",
        reply_markup=markup
    )


def is_start_command(message):
    return message.content_type == "text" and message.text and message.text.strip() == "/start"


def save_file_from_telegram(file_id, filename):
    file_info = bot.get_file(file_id)
    downloaded_file = bot.download_file(file_info.file_path)
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    with open(file_path, "wb") as file:
        file.write(downloaded_file)
    return file_path


def save_photo_or_document(message, prefix):
    """Зберігає фото або документ із Telegram у папку UPLOAD_FOLDER.
    Повертає file_id, file_path, file_type.
    """
    chat_id = message.chat.id
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    if message.content_type == "photo":
        file_id = message.photo[-1].file_id
        filename = f"{prefix}_{chat_id}_{timestamp}.jpg"
        file_path = save_file_from_telegram(file_id, filename)
        return file_id, file_path, "photo"

    if message.content_type == "document":
        file_id = message.document.file_id
        original_name = message.document.file_name or "document"
        filename = f"{prefix}_{chat_id}_{timestamp}_{original_name}"
        file_path = save_file_from_telegram(file_id, filename)
        return file_id, file_path, "document"

    return None, None, None


def main_menu(chat_id, message_id=None):
    show_screen(
        chat_id,
        "🧒 Головне меню\n\n"
        "Вітаємо у боті напряму допомоги дітям «Твій Хід».\n\n"
        "Тут можна подати запит на матеріальне забезпечення, лікування, протезування або переглянути освітні програми.",
        reply_markup=inline_buttons([
            ("🧒 Отримати допомогу", "menu_help"),
            ("🎓 Освітні програми", "menu_education"),
            ("📌 Статус запитів", "menu_status")
        ]),
        message_id=message_id
    )


@bot.message_handler(commands=["start"])
def start(message):
    handle_start_redirect(message)


@bot.message_handler(content_types=["contact"])
def get_contact(message):
    telegram_id = message.chat.id

    if telegram_id not in temp:
        temp[telegram_id] = {"telegram_id": telegram_id, "username": message.from_user.username}

    temp[telegram_id]["phone"] = message.contact.phone_number

    create_user(
        telegram_id=telegram_id,
        username=temp[telegram_id].get("username"),
        phone=temp[telegram_id].get("phone")
    )

    temp.pop(telegram_id, None)

    bot.send_message(telegram_id, "✅ Номер телефону підтверджено.", reply_markup=types.ReplyKeyboardRemove())
    main_menu(telegram_id)


@bot.callback_query_handler(func=lambda call: call.data == "menu_help")
def menu_help(call):
    ack_callback(call)
    show_screen(
        call.message.chat.id,
        "🧒 Отримати допомогу\n\nОберіть напрям допомоги.",
        reply_markup=inline_buttons([
            ("📦 Матеріальне забезпечення", "cat_material"),
            ("🏥 Лікування", "cat_treatment"),
            ("🦿 Протезування", "cat_prosthetics"),
            ("⬅️ Головне меню", "back_main")
        ]),
        message_id=call.message.message_id
    )


@bot.callback_query_handler(func=lambda call: call.data == "cat_material")
def material_menu(call):
    ack_callback(call)
    chat_id = call.message.chat.id

    temp[chat_id] = {
        "category": "material",
        "category_title": "Матеріальне забезпечення"
    }

    show_screen(
        chat_id,
        "📦 Матеріальне забезпечення\n\nОберіть, що саме потрібно.",
        reply_markup=inline_buttons([
            ("💻 Техніка", "sub_equipment"),
            ("👕 Одяг", "sub_clothes"),
            ("✏️ Канцелярія", "sub_stationery"),
            ("🏠 Предмети побуту", "sub_household"),
            ("⬅️ Назад", "menu_help")
        ]),
        message_id=call.message.message_id
    )


@bot.callback_query_handler(func=lambda call: call.data in ["cat_treatment", "cat_prosthetics"])
def direct_category(call):
    ack_callback(call)
    chat_id = call.message.chat.id

    if call.data == "cat_treatment":
        temp[chat_id] = {
            "category": "treatment",
            "category_title": "Лікування",
            "subcategory": "Довідка або опис захворювання",
            "needs_medical_file": True
        }
        freeze_previous_menu(
            chat_id,
            call.message.message_id,
            "✅ Обрано: 🏥 Лікування\n\nПочинаємо заповнення заявки."
        )
        send_step_message(
            chat_id,
            "🏥 Лікування\n\n"
            "Опишіть захворювання або ситуацію дитини. Після опису бот попросить додати довідку або фото документа."
        )
    else:
        temp[chat_id] = {
            "category": "prosthetics",
            "category_title": "Протезування",
            "subcategory": "Запит введений вручну",
            "needs_medical_file": False
        }
        freeze_previous_menu(
            chat_id,
            call.message.message_id,
            "✅ Обрано: 🦿 Протезування\n\nПочинаємо заповнення заявки."
        )
        send_step_message(
            chat_id,
            "🦿 Протезування\n\n"
            "Опишіть запит: що саме потрібно, для кого, які вже є документи або рекомендації лікаря."
        )

    bot.register_next_step_handler_by_chat_id(chat_id, get_description)


@bot.callback_query_handler(func=lambda call: call.data.startswith("sub_"))
def choose_material_subcategory(call):
    ack_callback(call)
    chat_id = call.message.chat.id

    subcategories = {
        "sub_equipment": "Техніка",
        "sub_clothes": "Одяг",
        "sub_stationery": "Канцелярія",
        "sub_household": "Предмети побуту"
    }

    temp[chat_id]["subcategory"] = subcategories[call.data]
    temp[chat_id]["needs_medical_file"] = False

    freeze_previous_menu(
        chat_id,
        call.message.message_id,
        f"✅ Обрано: 📦 Матеріальне забезпечення — {subcategories[call.data]}\n\nПочинаємо заповнення заявки."
    )

    send_step_message(
        chat_id,
        f"✍️ Опишіть запит: {subcategories[call.data]}.\n\n"
        "Напишіть, що саме потрібно, кількість, вік дитини та будь-які важливі деталі."
    )

    bot.register_next_step_handler_by_chat_id(chat_id, get_description)


def get_description(message):
    if is_start_command(message):
        handle_start_redirect(message)
        return

    chat_id = message.chat.id

    if message.content_type != "text" or not message.text:
        send_step_message(chat_id, "❗ Будь ласка, введіть опис текстом.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_description)
        return

    temp[chat_id]["description"] = message.text.strip()

    if temp[chat_id].get("needs_medical_file"):
        send_step_message(
            chat_id,
            "📎 Надішліть фото або файл довідки / медичного документа.\n\n"
            "Якщо документа немає — напишіть «немає»."
        )
        bot.register_next_step_handler_by_chat_id(chat_id, get_medical_file)
    else:
        ask_city(chat_id)


def get_medical_file(message):
    if is_start_command(message):
        handle_start_redirect(message)
        return

    chat_id = message.chat.id

    if message.content_type in ["photo", "document"]:
        file_id, file_path, file_type = save_photo_or_document(message, "children_medical")

        temp[chat_id]["medical_file_id"] = file_id
        temp[chat_id]["medical_file_path"] = file_path
        temp[chat_id]["medical_file_type"] = file_type

    elif message.content_type == "text" and message.text.strip().lower() == "немає":
        temp[chat_id]["medical_file_id"] = None
        temp[chat_id]["medical_file_path"] = None
        temp[chat_id]["medical_file_type"] = None

    else:
        send_step_message(chat_id, "❗ Надішліть фото/файл або напишіть «немає».")
        bot.register_next_step_handler_by_chat_id(chat_id, get_medical_file)
        return

    ask_city(chat_id)

def ask_city(chat_id):
    send_step_message(chat_id, "🏙 Вкажіть місто.\n\nЦе потрібно для коректної обробки запиту.")
    bot.register_next_step_handler_by_chat_id(chat_id, get_city)


def get_city(message):
    if is_start_command(message):
        handle_start_redirect(message)
        return

    chat_id = message.chat.id

    if message.content_type != "text" or not message.text:
        send_step_message(chat_id, "❗ Введіть місто текстом.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_city)
        return

    temp[chat_id]["city"] = message.text.strip()

    send_step_message(
        chat_id,
        "📄 Паспортні дані одного з батьків / опікуна\n\n"
        "Надішліть фото або файл документа."
    )
    bot.register_next_step_handler_by_chat_id(chat_id, get_passport_file)


def get_passport_file(message):
    if is_start_command(message):
        handle_start_redirect(message)
        return

    chat_id = message.chat.id

    if message.content_type in ["photo", "document"]:
        file_id, file_path, file_type = save_photo_or_document(message, "children_passport")

        temp[chat_id]["passport_file_id"] = file_id
        temp[chat_id]["passport_file_path"] = file_path
        temp[chat_id]["passport_file_type"] = file_type

        if file_type == "photo":
            temp[chat_id]["passport_data"] = "Надіслано фото паспорта"
        else:
            temp[chat_id]["passport_data"] = "Надіслано файл паспорта"
    else:
        send_step_message(chat_id, "❗ Надішліть паспортні дані саме фото або файлом.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_passport_file)
        return

    show_application(chat_id)

def show_application(chat_id):
    data = temp[chat_id]
    user = get_user_by_telegram_id(chat_id)

    username = f"@{user['username']}" if user and user.get("username") else "Не вказано"
    phone = user.get("phone") if user else "Не вказано"

    # Показ медичного документа, якщо він був доданий.
    # Для матеріального забезпечення / протезування цього ключа може не бути — тому використовуємо get().
    if data.get("medical_file_id"):
        if data.get("medical_file_type") == "photo":
            bot.send_photo(
                chat_id,
                data["medical_file_id"],
                caption="📎 Медичний документ, доданий до запиту"
            )
        else:
            bot.send_document(
                chat_id,
                data["medical_file_id"],
                caption="📎 Медичний документ, доданий до запиту"
            )

    # Показ паспорта / документа опікуна.
    if data.get("passport_file_id"):
        if data.get("passport_file_type") == "photo":
            bot.send_photo(
                chat_id,
                data["passport_file_id"],
                caption="📄 Паспортні дані, додані до запиту"
            )
        else:
            bot.send_document(
                chat_id,
                data["passport_file_id"],
                caption="📄 Паспортні дані, додані до запиту"
            )

    medical_text = "додано фото/файл" if data.get("medical_file_path") else "не додано"

    text = (
        "📋 Попередній перегляд запиту\n\n"
        f"🔗 Username: {username}\n"
        f"📞 Телефон: {phone}\n"
        f"🧒 Напрям: {data['category_title']}\n"
        f"🔹 Уточнення: {data['subcategory']}\n"
        f"📝 Опис: {data['description']}\n"
        f"🏙 Місто: {data['city']}\n"
        f"📄 Паспортні дані: додано фото/файл\n"
        f"📎 Медичний документ: {medical_text}\n\n"
        "Якщо все правильно — підтвердіть надсилання запиту."
    )

    bot.send_message(
        chat_id,
        text,
        reply_markup=inline_buttons([
            ("✅ Надіслати запит", "confirm_send"),
            ("❌ Скасувати", "cancel_application")
        ])
    )


@bot.callback_query_handler(func=lambda call: call.data == "confirm_send")
def confirm_send(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    data = temp[chat_id]

    application_id = create_children_application(
        telegram_id=chat_id,
        category=data["category"],
        category_title=data["category_title"],
        subcategory=data["subcategory"],
        description=data["description"],
        city=data["city"],
        passport_data=data["passport_data"],
        passport_file_path=data.get("passport_file_path"),
        passport_file_id=data.get("passport_file_id"),
        passport_file_type=data.get("passport_file_type"),
        medical_file_path=data.get("medical_file_path"),
        medical_file_id=data.get("medical_file_id")
    )

    temp.pop(chat_id, None)

    bot.send_message(
        chat_id,
        f"✅ Запит №{application_id} успішно надіслано.\n\n"
        "Ваше звернення передано на розгляд менеджеру."
    )

    main_menu(chat_id)


@bot.callback_query_handler(func=lambda call: call.data == "cancel_application")
def cancel_application(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    temp.pop(chat_id, None)
    bot.clear_step_handler_by_chat_id(chat_id)
    bot.send_message(chat_id, "❌ Запит скасовано.")
    main_menu(chat_id)


@bot.callback_query_handler(func=lambda call: call.data == "menu_education")
def menu_education(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    temp[chat_id] = {"education": True}

    freeze_previous_menu(
        chat_id,
        call.message.message_id,
        "✅ Обрано: 🎓 Освітні програми\n\nПочинаємо підбір програм."
    )

    send_step_message(
        chat_id,
        "🎓 Освітні програми\n\n"
        "Напишіть інтереси дитини.\n\n"
        "Наприклад: малювання, спорт, англійська, програмування, музика."
    )

    bot.register_next_step_handler_by_chat_id(chat_id, get_education_interests)


def get_education_interests(message):
    if is_start_command(message):
        handle_start_redirect(message)
        return

    chat_id = message.chat.id

    if message.content_type != "text" or not message.text:
        send_step_message(chat_id, "❗ Введіть інтереси текстом.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_education_interests)
        return

    temp[chat_id]["interests"] = message.text.strip()
    send_step_message(chat_id, "🎂 Вкажіть вік дитини числом.\n\nНаприклад: 9")
    bot.register_next_step_handler_by_chat_id(chat_id, get_education_age)


def get_education_age(message):
    if is_start_command(message):
        handle_start_redirect(message)
        return

    chat_id = message.chat.id

    try:
        age = int(message.text.strip())
        if age <= 0 or age > 18:
            raise ValueError
    except Exception:
        send_step_message(chat_id, "❗ Введіть коректний вік дитини від 1 до 18.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_education_age)
        return

    temp[chat_id]["age"] = age
    send_step_message(chat_id, "🏙 Вкажіть місто для підбору освітніх програм.")
    bot.register_next_step_handler_by_chat_id(chat_id, get_education_city)


def get_education_city(message):
    if is_start_command(message):
        handle_start_redirect(message)
        return

    chat_id = message.chat.id

    if message.content_type != "text" or not message.text:
        send_step_message(chat_id, "❗ Введіть місто текстом.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_education_city)
        return

    city = message.text.strip()
    age = temp[chat_id]["age"]
    interests = temp[chat_id]["interests"]

    programs = get_education_programs(city, age, interests)

    if not programs:
        send_step_message(
            chat_id,
            "🎓 Наразі немає доступних освітніх програм за вашими параметрами.\n\n"
            "Слідкуйте за анонсами на сайті та в Instagram фонду."
        )
        temp.pop(chat_id, None)
        main_menu(chat_id)
        return

    text = "🎓 Доступні освітні програми\n\n"

    for program in programs:
        text += (
            f"• {program['title']}\n"
            f"Місто: {program['city']}\n"
            f"Вік: {program['age_from']}-{program['age_to']}\n"
            f"Інтереси: {program['interests']}\n"
            f"Опис: {program['description']}\n"
        )

        if program.get("link"):
            text += f"Посилання: {program['link']}\n"

        text += "\n"

    temp.pop(chat_id, None)

    bot.send_message(
        chat_id,
        text,
        reply_markup=inline_buttons([
            ("🎓 Шукати ще", "menu_education"),
            ("⬅️ Головне меню", "back_main")
        ])
    )


@bot.callback_query_handler(func=lambda call: call.data == "menu_status")
def menu_status(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    applications = get_user_applications(chat_id)

    if not applications:
        show_screen(
            chat_id,
            "📌 Статус запитів\n\nУ вас поки що немає надісланих запитів.",
            reply_markup=inline_buttons([
                ("🧒 Отримати допомогу", "menu_help"),
                ("⬅️ Головне меню", "back_main")
            ]),
            message_id=call.message.message_id
        )
        return

    status_names = {
        "new": "Новий",
        "processing": "В обробці",
        "approved": "Погоджено",
        "declined": "Відмовлено",
        "completed": "Завершено"
    }

    text = "📌 Статус ваших запитів\n\n"

    for app in applications:
        status = status_names.get(app["status"], app["status"])
        text += (
            f"🆔 Запит №{app['id']}\n"
            f"🧒 Напрям: {app['category_title']}\n"
            f"🔹 Уточнення: {app['subcategory']}\n"
            f"📍 Статус: {status}\n"
            f"🕓 Дата створення: {app['created_at']}\n"
        )

        if app.get("decline_reason"):
            text += f"❗ Причина відмови: {app['decline_reason']}\n"
        if app.get("manager_comment"):
            text += f"💬 Коментар менеджера: {app['manager_comment']}\n"

        text += "\n"

    show_screen(
        chat_id,
        text,
        reply_markup=inline_buttons([
            ("🔄 Оновити статус", "menu_status"),
            ("⬅️ Головне меню", "back_main")
        ]),
        message_id=call.message.message_id
    )


@bot.callback_query_handler(func=lambda call: call.data == "back_main")
def back_main(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    bot.clear_step_handler_by_chat_id(chat_id)
    temp.pop(chat_id, None)
    main_menu(chat_id, call.message.message_id)


@bot.message_handler(func=lambda message: True)
def unknown(message):
    send_step_message(message.chat.id, "Для початку роботи натисніть /start.")


while True:
    try:
        print("Бот допомоги дітям запущено...")
        bot.infinity_polling(timeout=60, long_polling_timeout=60, skip_pending=True)
    except requests.exceptions.ConnectionError:
        print("Втрачено зʼєднання з Telegram. Повтор через 5 секунд...")
        time.sleep(5)
    except Exception as e:
        print(f"Помилка: {e}")
        time.sleep(5)
