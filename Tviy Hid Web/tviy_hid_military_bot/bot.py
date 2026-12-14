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
    create_military_application,
    get_user_applications
)

bot = telebot.TeleBot(BOT_TOKEN)

UPLOAD_FOLDER = "uploads/military"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

temp = {}
active_menu_message = {}


def ack_callback(call):
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass

    try:
        bot.clear_step_handler_by_chat_id(call.message.chat.id)
    except Exception:
        pass


def is_start_command(message):
    return message.content_type == "text" and message.text and message.text.strip().lower().startswith("/start")


def reset_to_main_menu(message):
    chat_id = message.chat.id
    temp.pop(chat_id, None)
    try:
        bot.clear_step_handler_by_chat_id(chat_id)
    except Exception:
        pass
    main_menu(chat_id)


def main_menu_inline():
    return inline_buttons([], add_main_menu=True)


def send_text(chat_id, text, **kwargs):
    if "reply_markup" not in kwargs or kwargs.get("reply_markup") is None:
        kwargs["reply_markup"] = main_menu_inline()
    return bot.send_message(chat_id, text, **kwargs)


def inline_buttons(buttons, add_main_menu=True):
    markup = types.InlineKeyboardMarkup()
    has_main_menu = False

    for text, callback in buttons:
        if callback == "back_main":
            has_main_menu = True
            text = "⬅️ Головне меню"
        markup.add(types.InlineKeyboardButton(text, callback_data=callback))

    if add_main_menu and not has_main_menu:
        markup.add(types.InlineKeyboardButton("⬅️ Головне меню", callback_data="back_main"))

    return markup



def show_screen(chat_id, text, reply_markup=None, message_id=None):
    """
    Меню редагується в одному активному повідомленні.
    Якщо користувач натискає «Головне меню» або переходить між пунктами меню,
    редагується саме те меню, з якого він натиснув кнопку.
    Звичайні повідомлення для введення даних надсилаються окремо.
    """
    if message_id:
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




def remove_inline_buttons(chat_id, message_id):
    """
    Прибирає inline-кнопки з попереднього меню, коли бот уже перейшов
    до введення даних. Так користувач не зможе натискати старі кнопки
    після того, як сценарій заявки вже почався.
    """
    if not message_id:
        return

    try:
        bot.edit_message_reply_markup(
            chat_id=chat_id,
            message_id=message_id,
            reply_markup=None
        )
    except Exception:
        pass


def save_file_from_telegram(file_id, filename):
    file_info = bot.get_file(file_id)
    downloaded_file = bot.download_file(file_info.file_path)
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    with open(file_path, "wb") as file:
        file.write(downloaded_file)
    return file_path


def save_uploaded_file(message, prefix):
    chat_id = message.chat.id
    if message.content_type == "photo":
        file_id = message.photo[-1].file_id
        filename = f"{prefix}_{chat_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        file_path = save_file_from_telegram(file_id, filename)
        return {"file_id": file_id, "file_path": file_path, "file_type": "photo"}
    if message.content_type == "document":
        file_id = message.document.file_id
        original_name = message.document.file_name or "document"
        filename = f"{prefix}_{chat_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{original_name}"
        file_path = save_file_from_telegram(file_id, filename)
        return {"file_id": file_id, "file_path": file_path, "file_type": "document"}
    return None


def send_saved_file(chat_id, file_id, file_type, caption):
    if not file_id:
        return
    if file_type == "photo":
        bot.send_photo(chat_id, file_id, caption=caption)
    else:
        bot.send_document(chat_id, file_id, caption=caption)


def set_empty_files(chat_id):
    temp[chat_id]["certificate_file_id"] = None
    temp[chat_id]["certificate_file_path"] = None
    temp[chat_id]["certificate_file_type"] = None


def main_menu(chat_id, message_id=None):
    show_screen(
        chat_id,
        "🪖 Головне меню\n\n"
        "Вітаємо у боті напряму допомоги військовим «Твій Хід».\n\n"
        "Тут можна подати запит на матеріальне забезпечення, медичне забезпечення, психологічну допомогу, протезування або захисне спорядження.",
        reply_markup=inline_buttons([
            ("🪖 Отримати допомогу", "menu_help"),
            ("📌 Статус запитів", "menu_status")
        ], add_main_menu=False),
        message_id=message_id
    )


@bot.message_handler(commands=["start"])
def start(message):
    telegram_id = message.chat.id
    temp.pop(telegram_id, None)
    try:
        bot.clear_step_handler_by_chat_id(telegram_id)
    except Exception:
        pass
    user = get_user_by_telegram_id(telegram_id)
    if user:
        main_menu(telegram_id)
        return
    temp[telegram_id] = {"telegram_id": telegram_id, "username": message.from_user.username}
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add(types.KeyboardButton("📱 Поділитися номером телефону", request_contact=True))
    bot.send_message(
        telegram_id,
        "👋 Вітаємо!\n\n"
        "Це бот напряму допомоги військовим.\n\n"
        "Для початку потрібно підтвердити номер телефону в Telegram. Це потрібно, щоб менеджер міг звʼязатися з вами щодо запиту.\n\n"
        "Натисніть кнопку нижче та поділіться номером телефону.",
        reply_markup=markup
    )


@bot.message_handler(content_types=["contact"])
def get_contact(message):
    telegram_id = message.chat.id
    if telegram_id not in temp:
        temp[telegram_id] = {"telegram_id": telegram_id, "username": message.from_user.username}
    temp[telegram_id]["phone"] = message.contact.phone_number
    create_user(telegram_id=telegram_id, username=temp[telegram_id].get("username"), phone=temp[telegram_id].get("phone"))
    temp.pop(telegram_id, None)
    bot.send_message(telegram_id, "✅ Номер телефону підтверджено.", reply_markup=types.ReplyKeyboardRemove())
    main_menu(telegram_id)


@bot.callback_query_handler(func=lambda call: call.data == "menu_help")
def menu_help(call):
    ack_callback(call)
    show_screen(
        call.message.chat.id,
        "🪖 Отримати допомогу\n\nОберіть напрям допомоги.",
        reply_markup=inline_buttons([
            ("📦 Матеріальне забезпечення", "cat_material"),
            ("🏥 Медичне забезпечення", "cat_medical"),
            ("🧠 Психологічна допомога", "cat_psychological"),
            ("🦿 Протезування", "cat_prosthetics"),
            ("🛡 Захисне спорядження", "cat_protective"),
            ("⬅️ Головне меню", "back_main")
        ]),
        message_id=call.message.message_id
    )


@bot.callback_query_handler(func=lambda call: call.data == "cat_material")
def material_menu(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    temp[chat_id] = {"category": "material", "category_title": "Матеріальне забезпечення"}
    set_empty_files(chat_id)
    show_screen(
        chat_id,
        "📦 Матеріальне забезпечення\n\nОберіть варіант або опишіть запит вручну.",
        reply_markup=inline_buttons([
            ("👕 Форма / одяг", "sub_uniform"),
            ("🎒 Рюкзаки / сумки", "sub_bags"),
            ("🔋 Зарядні станції / павербанки", "sub_power"),
            ("🧦 Термобілизна / шкарпетки", "sub_thermal"),
            ("✍️ Інше", "sub_manual_material"),
            ("⬅️ Головне меню", "back_main")
        ]),
        message_id=call.message.message_id
    )


@bot.callback_query_handler(func=lambda call: call.data == "cat_medical")
def medical_menu(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    temp[chat_id] = {"category": "medical", "category_title": "Медичне забезпечення"}
    set_empty_files(chat_id)
    show_screen(
        chat_id,
        "🏥 Медичне забезпечення\n\nОберіть напрям.",
        reply_markup=inline_buttons([
            ("💊 Фармацевтика", "sub_pharma"),
            ("🩺 Медична техніка", "sub_medical_equipment"),
            ("✍️ Інше", "sub_manual_medical"),
            ("⬅️ Головне меню", "back_main")
        ]),
        message_id=call.message.message_id
    )


@bot.callback_query_handler(func=lambda call: call.data == "cat_psychological")
def psychological_menu(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    temp[chat_id] = {"category": "psychological", "category_title": "Психологічна допомога"}
    set_empty_files(chat_id)
    show_screen(
        chat_id,
        "🧠 Психологічна допомога\n\nВи можете залишити запит або обрати звʼязок з менеджером.",
        reply_markup=inline_buttons([
            ("📞 Звʼязок з менеджером", "sub_manager_contact"),
            ("✍️ Залишити запит", "sub_psychological_request"),
            ("⬅️ Головне меню", "back_main")
        ]),
        message_id=call.message.message_id
    )


@bot.callback_query_handler(func=lambda call: call.data in ["cat_prosthetics", "cat_protective"])
def direct_category(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    if call.data == "cat_prosthetics":
        temp[chat_id] = {"category": "prosthetics", "category_title": "Протезування", "subcategory": "Запит введений вручну"}
        set_empty_files(chat_id)
        remove_inline_buttons(chat_id, call.message.message_id)
        send_text(chat_id, "🦿 Протезування\n\nОпишіть запит: що саме потрібно, яка ситуація, які документи або рекомендації вже є.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_request_text)
        return
    temp[chat_id] = {"category": "protective", "category_title": "Захисне спорядження"}
    set_empty_files(chat_id)
    show_screen(
        chat_id,
        "🛡 Захисне спорядження\n\nОберіть варіант або опишіть запит вручну.",
        reply_markup=inline_buttons([
            ("🦺 Бронежилет / плити", "sub_body_armor"),
            ("🪖 Шолом", "sub_helmet"),
            ("👓 Тактичні окуляри", "sub_glasses"),
            ("🧤 Рукавиці / наколінники", "sub_gloves_knee"),
            ("✍️ Інше", "sub_manual_protective"),
            ("⬅️ Головне меню", "back_main")
        ]),
        message_id=call.message.message_id
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("sub_"))
def choose_subcategory(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    subcategories = {
        "sub_uniform": "Форма / одяг",
        "sub_bags": "Рюкзаки / сумки",
        "sub_power": "Зарядні станції / павербанки",
        "sub_thermal": "Термобілизна / шкарпетки",
        "sub_manual_material": "Запит введений вручну",
        "sub_pharma": "Фармацевтика",
        "sub_medical_equipment": "Медична техніка",
        "sub_manual_medical": "Запит введений вручну",
        "sub_manager_contact": "Звʼязок з менеджером",
        "sub_psychological_request": "Психологічна допомога",
        "sub_body_armor": "Бронежилет / плити",
        "sub_helmet": "Шолом",
        "sub_glasses": "Тактичні окуляри",
        "sub_gloves_knee": "Рукавиці / наколінники",
        "sub_manual_protective": "Запит введений вручну"
    }
    temp[chat_id]["subcategory"] = subcategories[call.data]
    remove_inline_buttons(chat_id, call.message.message_id)

    if call.data == "sub_manager_contact":
        temp[chat_id]["request_text"] = "Користувач хоче звʼязатися з менеджером щодо психологічної допомоги"
        ask_full_name(chat_id)
        return
    send_text(chat_id, "✍️ Опишіть запит вручну.\n\nНапишіть, що саме потрібно, кількість, місто/підрозділ за потреби та інші важливі деталі.")
    bot.register_next_step_handler_by_chat_id(chat_id, get_request_text)


def get_request_text(message):
    chat_id = message.chat.id
    if is_start_command(message):
        reset_to_main_menu(message)
        return
    if message.content_type != "text" or not message.text:
        send_text(chat_id, "❗ Будь ласка, введіть запит текстом.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_request_text)
        return
    temp[chat_id]["request_text"] = message.text.strip()
    ask_full_name(chat_id)


def ask_full_name(chat_id):
    send_text(chat_id, "👤 Вкажіть ваше ПІБ.\n\nНаприклад: Іваненко Марія")
    bot.register_next_step_handler_by_chat_id(chat_id, get_full_name)


def get_full_name(message):
    chat_id = message.chat.id
    if is_start_command(message):
        reset_to_main_menu(message)
        return
    if message.content_type != "text" or not message.text:
        send_text(chat_id, "❗ Введіть ПІБ текстом.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_full_name)
        return
    full_name = message.text.strip()
    if len(full_name.split()) < 2:
        send_text(chat_id, "❗ Вкажіть хоча б імʼя та прізвище.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_full_name)
        return
    temp[chat_id]["full_name"] = full_name
    send_text(chat_id, "📄 Посвідчення учасника бойових дій\n\nНадішліть фото або файл посвідчення.")
    bot.register_next_step_handler_by_chat_id(chat_id, get_certificate_file)


def get_certificate_file(message):
    chat_id = message.chat.id
    if is_start_command(message):
        reset_to_main_menu(message)
        return
    saved = save_uploaded_file(message, "military_certificate")
    if not saved:
        send_text(chat_id, "❗ Надішліть посвідчення саме фото або файлом.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_certificate_file)
        return
    temp[chat_id]["certificate_file_id"] = saved["file_id"]
    temp[chat_id]["certificate_file_path"] = saved["file_path"]
    temp[chat_id]["certificate_file_type"] = saved["file_type"]
    show_application(chat_id)


def show_application(chat_id):
    data = temp[chat_id]
    user = get_user_by_telegram_id(chat_id)
    username = f"@{user['username']}" if user and user.get("username") else "Не вказано"
    phone = user.get("phone") if user else "Не вказано"
    send_saved_file(chat_id, data.get("certificate_file_id"), data.get("certificate_file_type"), "📄 Посвідчення УБД, додане до запиту")
    text = (
        "📋 Попередній перегляд запиту\n\n"
        f"👤 ПІБ: {data['full_name']}\n"
        f"🔗 Username: {username}\n"
        f"📞 Телефон: {phone}\n"
        f"🪖 Напрям: {data['category_title']}\n"
        f"🔹 Уточнення: {data['subcategory']}\n"
        f"📝 Запит: {data['request_text']}\n"
        f"📄 Посвідчення УБД: додано фото/файл\n\n"
        "Якщо все правильно — підтвердіть надсилання запиту."
    )
    send_text(chat_id, text, reply_markup=inline_buttons([("✅ Надіслати запит", "confirm_send"), ("❌ Скасувати", "cancel_application")]))


@bot.callback_query_handler(func=lambda call: call.data == "confirm_send")
def confirm_send(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    data = temp[chat_id]
    application_id = create_military_application(
        telegram_id=chat_id,
        category=data["category"],
        category_title=data["category_title"],
        subcategory=data["subcategory"],
        request_text=data["request_text"],
        full_name=data["full_name"],
        certificate_file_path=data.get("certificate_file_path"),
        certificate_file_id=data.get("certificate_file_id"),
        certificate_file_type=data.get("certificate_file_type")
    )
    temp.pop(chat_id, None)
    send_text(chat_id, f"✅ Запит №{application_id} успішно надіслано.\n\nВаше звернення передано на розгляд менеджеру.")
    main_menu(chat_id)


@bot.callback_query_handler(func=lambda call: call.data == "cancel_application")
def cancel_application(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    temp.pop(chat_id, None)
    bot.clear_step_handler_by_chat_id(chat_id)
    send_text(chat_id, "❌ Запит скасовано.")
    main_menu(chat_id)


@bot.callback_query_handler(func=lambda call: call.data == "menu_status")
def menu_status(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    applications = get_user_applications(chat_id)
    if not applications:
        show_screen(chat_id, "📌 Статус запитів\n\nУ вас поки що немає надісланих запитів.", reply_markup=inline_buttons([("🪖 Отримати допомогу", "menu_help"), ("⬅️ Головне меню", "back_main")]), message_id=call.message.message_id)
        return
    status_names = {"new": "Новий", "processing": "В обробці", "approved": "Погоджено", "declined": "Відмовлено", "completed": "Завершено"}
    text = "📌 Статус ваших запитів\n\n"
    for app in applications:
        status = status_names.get(app["status"], app["status"])
        text += f"🆔 Запит №{app['id']}\n🪖 Напрям: {app['category_title']}\n🔹 Уточнення: {app['subcategory']}\n📍 Статус: {status}\n🕓 Дата створення: {app['created_at']}\n"
        if app.get("decline_reason"):
            text += f"❗ Причина відмови: {app['decline_reason']}\n"
        if app.get("manager_comment"):
            text += f"💬 Коментар менеджера: {app['manager_comment']}\n"
        text += "\n"
    show_screen(chat_id, text, reply_markup=inline_buttons([("🔄 Оновити статус", "menu_status"), ("⬅️ Головне меню", "back_main")]), message_id=call.message.message_id)


@bot.callback_query_handler(func=lambda call: call.data == "back_main")
def back_main(call):
    ack_callback(call)
    main_menu(call.message.chat.id, call.message.message_id)


@bot.message_handler(func=lambda message: True)
def unknown(message):
    send_text(message.chat.id, "Для початку роботи натисніть /start.")


while True:
    try:
        print("Бот допомоги військовим запущено...")
        bot.infinity_polling(timeout=60, long_polling_timeout=60, skip_pending=True)
    except requests.exceptions.ConnectionError:
        print("Втрачено зʼєднання з Telegram. Повтор через 5 секунд...")
        time.sleep(5)
    except Exception as e:
        print(f"Помилка: {e}")
        time.sleep(5)
