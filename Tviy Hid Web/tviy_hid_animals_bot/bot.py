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
    update_user_full_name,
    create_animal_application,
    get_user_applications
)

bot = telebot.TeleBot(BOT_TOKEN)

UPLOAD_FOLDER = "uploads/animals"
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
    return (
        message.content_type == "text"
        and message.text
        and message.text.strip().lower().startswith("/start")
    )


def reset_to_main_menu(message):
    chat_id = message.chat.id
    temp.pop(chat_id, None)

    try:
        bot.clear_step_handler_by_chat_id(chat_id)
    except Exception:
        pass

    main_menu(chat_id)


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


def main_menu_inline():
    return inline_buttons([], add_main_menu=True)


def send_text(chat_id, text, **kwargs):
    """
    Звичайні повідомлення для введення даних надсилаються окремо.
    Під ними автоматично є кнопка повернення в головне меню.
    """
    if "reply_markup" not in kwargs or kwargs.get("reply_markup") is None:
        kwargs["reply_markup"] = main_menu_inline()

    return bot.send_message(chat_id, text, **kwargs)


def show_screen(chat_id, text, reply_markup=None, message_id=None):
    """
    Меню редагується в одному активному повідомленні.
    Якщо передано message_id — бот редагує саме це повідомлення.
    Якщо редагування неможливе — надсилає нове меню.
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


def remove_menu_buttons(chat_id, message_id):
    """
    Коли користувач вже обрав конкретну допомогу і бот переходить
    до збору даних, кнопки в попередньому меню видаляються.
    """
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


def main_menu(chat_id, message_id=None):
    show_screen(
        chat_id,
        "🐾 Головне меню\n\n"
        "Вітаємо у боті допомоги тваринам «Твій Хід».\n\n"
        "У розділі «Отримати допомогу» можна подати запит на лікування, пошук волонтерів, обладнання для притулку, їжу та інші необхідні речі або юридичну допомогу.\n\n"
        "Бот поетапно збере інформацію та передасть запит менеджеру.",
        reply_markup=inline_buttons([
            ("🐾 Отримати допомогу", "menu_help"),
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

    temp[telegram_id] = {
        "telegram_id": telegram_id,
        "username": message.from_user.username
    }

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add(types.KeyboardButton("📱 Поділитися номером телефону", request_contact=True))

    bot.send_message(
        telegram_id,
        "👋 Вітаємо!\n\n"
        "Це бот напряму допомоги тваринам.\n\n"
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

    create_user(
        telegram_id=telegram_id,
        username=temp[telegram_id].get("username"),
        phone=temp[telegram_id].get("phone")
    )
    temp.pop(telegram_id, None)

    bot.send_message(
        telegram_id,
        "✅ Номер телефону підтверджено.",
        reply_markup=types.ReplyKeyboardRemove()
    )
    main_menu(telegram_id)


@bot.callback_query_handler(func=lambda call: call.data == "menu_help")
def menu_help(call):
    ack_callback(call)
    show_screen(
        call.message.chat.id,
        "🐾 Отримати допомогу\n\n"
        "Оберіть напрям, за яким хочете надіслати запит.",
        reply_markup=inline_buttons([
            ("🏥 Лікування", "cat_treatment"),
            ("🙋 Пошук волонтерів", "cat_volunteers"),
            ("🏠 Обладнання притулків", "cat_shelter_equipment"),
            ("🥣 Забезпечення їжею та усім необхідним", "cat_food_supplies"),
            ("⚖️ Юридична допомога", "cat_legal"),
            ("⬅️ Головне меню", "back_main")
        ]),
        message_id=call.message.message_id
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("cat_"))
def choose_category(call):
    ack_callback(call)
    chat_id = call.message.chat.id

    categories = {
        "cat_treatment": ("treatment", "Лікування"),
        "cat_volunteers": ("volunteers", "Пошук волонтерів"),
        "cat_shelter_equipment": ("shelter_equipment", "Обладнання притулків"),
        "cat_food_supplies": ("food_supplies", "Забезпечення їжею та усім необхідним"),
        "cat_legal": ("legal", "Юридична допомога")
    }

    category, category_title = categories[call.data]
    temp[chat_id] = {
        "category": category,
        "category_title": category_title,
        "needs_photo": category == "treatment"
    }

    # Після вибору конкретного напряму кнопки в попередньому меню прибираються,
    # щоб користувач не міг повторно натискати старі варіанти під час введення даних.
    remove_menu_buttons(chat_id, call.message.message_id)

    if category == "treatment":
        send_text(
            chat_id,
            "🏥 Лікування\n\n"
            "Опишіть запит вручну та додайте деталі: яка тварина потребує допомоги, що сталося, яка допомога потрібна.\n\n"
            "Після опису бот попросить надіслати фото."
        )
    elif category == "volunteers":
        send_text(
            chat_id,
            "🙋 Пошук волонтерів\n\n"
            "Опишіть, які саме волонтери потрібні, для чого, у якому місті та на який період."
        )
    elif category == "shelter_equipment":
        send_text(
            chat_id,
            "🏠 Обладнання притулків\n\n"
            "Опишіть, яке обладнання потрібне притулку та в якій кількості."
        )
    elif category == "food_supplies":
        send_text(
            chat_id,
            "🥣 Забезпечення їжею та усім необхідним\n\n"
            "Опишіть, яка саме їжа, ліки або речі потрібні та для скількох тварин."
        )
    else:
        send_text(
            chat_id,
            "⚖️ Юридична допомога\n\n"
            "Опишіть вашу ситуацію та яку юридичну консультацію або підтримку потрібно надати."
        )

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

    if temp[chat_id].get("needs_photo"):
        send_text(
            chat_id,
            "📸 Надішліть фото тварини або документа/рахунку, який підтверджує потребу в лікуванні."
        )
        bot.register_next_step_handler_by_chat_id(chat_id, get_treatment_photo)
    else:
        ask_full_name(chat_id)


def get_treatment_photo(message):
    chat_id = message.chat.id

    if is_start_command(message):
        reset_to_main_menu(message)
        return

    if message.content_type != "photo":
        send_text(chat_id, "❗ Для запиту на лікування потрібно надіслати саме фото.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_treatment_photo)
        return

    file_id = message.photo[-1].file_id
    filename = f"animal_treatment_{chat_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    file_path = save_file_from_telegram(file_id, filename)

    temp[chat_id]["photo_file_id"] = file_id
    temp[chat_id]["photo_path"] = file_path

    ask_full_name(chat_id)


def ask_full_name(chat_id):
    send_text(
        chat_id,
        "👤 Вкажіть ваше ПІБ.\n\n"
        "Наприклад: Іваненко Марія"
    )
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
    update_user_full_name(chat_id, full_name)

    send_text(
        chat_id,
        "🏠 Вкажіть назву притулку, якщо запит від притулку.\n\n"
        "Якщо це особистий запит — натисніть «Пропустити».",
        reply_markup=inline_buttons([
            ("➡️ Пропустити", "skip_shelter")
        ])
    )
    bot.register_next_step_handler_by_chat_id(chat_id, get_shelter_name)


@bot.callback_query_handler(func=lambda call: call.data == "skip_shelter")
def skip_shelter(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    temp[chat_id]["shelter_name"] = "Не вказано"

    remove_menu_buttons(chat_id, call.message.message_id)

    bot.clear_step_handler_by_chat_id(chat_id)
    show_application(chat_id)


def get_shelter_name(message):
    chat_id = message.chat.id

    if is_start_command(message):
        reset_to_main_menu(message)
        return

    if message.content_type != "text" or not message.text:
        temp[chat_id]["shelter_name"] = "Не вказано"
    else:
        temp[chat_id]["shelter_name"] = message.text.strip()

    show_application(chat_id)


def show_application(chat_id):
    data = temp[chat_id]
    user = get_user_by_telegram_id(chat_id)
    username = f"@{user['username']}" if user and user.get("username") else "Не вказано"
    phone = user.get("phone") if user else "Не вказано"

    if data.get("photo_file_id"):
        bot.send_photo(chat_id, data["photo_file_id"], caption="📸 Фото, додане до запиту")

    text = (
        "📋 Попередній перегляд запиту\n\n"
        f"👤 ПІБ: {data['full_name']}\n"
        f"🔗 Username: {username}\n"
        f"📞 Телефон: {phone}\n"
        f"🐾 Напрям: {data['category_title']}\n"
        f"📝 Запит: {data['request_text']}\n"
        f"🏠 Назва притулку: {data['shelter_name']}\n\n"
        "Якщо все правильно — підтвердіть надсилання запиту."
    )

    send_text(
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

    application_id = create_animal_application(
        telegram_id=chat_id,
        category=data["category"],
        category_title=data["category_title"],
        request_text=data["request_text"],
        full_name=data["full_name"],
        shelter_name=data["shelter_name"],
        photo_path=data.get("photo_path"),
        photo_file_id=data.get("photo_file_id")
    )

    temp.pop(chat_id, None)

    send_text(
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
    send_text(chat_id, "❌ Запит скасовано.")
    main_menu(chat_id)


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
                ("🐾 Отримати допомогу", "menu_help"),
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
            f"🐾 Напрям: {app['category_title']}\n"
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
    temp.pop(chat_id, None)
    bot.clear_step_handler_by_chat_id(chat_id)
    main_menu(chat_id, call.message.message_id)


@bot.message_handler(func=lambda message: True)
def unknown(message):
    send_text(message.chat.id, "Для початку роботи натисніть /start.")


while True:
    try:
        print("Бот допомоги тваринам запущено...")
        bot.infinity_polling(timeout=60, long_polling_timeout=60, skip_pending=True)
    except requests.exceptions.ConnectionError:
        print("Втрачено зʼєднання з Telegram. Повтор через 5 секунд...")
        time.sleep(5)
    except Exception as e:
        print(f"Помилка: {e}")
        time.sleep(5)
