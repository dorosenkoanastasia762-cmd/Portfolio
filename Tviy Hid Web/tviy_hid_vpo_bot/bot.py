import os
from datetime import datetime, date
import time
import requests
import telebot
from telebot import types

from config import BOT_TOKEN
from database import (
    get_user_by_telegram_id,
    create_user,
    update_user_city,
    update_user_name,
    add_child,
    get_children,
    delete_child,
    create_application,
    get_events_by_city_and_age,
    get_user_applications
)

HOTLINE_PHONE = "+380975275420"
HOTLINE_PHONE_TEXT = "+380975275420"

bot = telebot.TeleBot(BOT_TOKEN)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

temp = {}



def ack_callback(call):
    """
    Прибирає 'мигання' / loading-стан inline-кнопки після натискання.
    Також очищає очікування тексту/фото з попереднього кроку,
    якщо користувач передумав і натиснув іншу inline-кнопку.
    """
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass

    try:
        bot.clear_step_handler_by_chat_id(call.message.chat.id)
    except Exception:
        pass

def inline_buttons(buttons, add_main_menu=True):
    """
    Створює inline-клавіатуру під повідомленням.
    Кнопка «Головне меню» автоматично додається майже всюди,
    щоб не створювати нижнє системне меню Telegram.
    """
    markup = types.InlineKeyboardMarkup()

    has_main_menu = False
    for text, callback in buttons:
        if callback == "back_main":
            has_main_menu = True
        markup.add(types.InlineKeyboardButton(text, callback_data=callback))

    if add_main_menu and not has_main_menu:
        markup.add(types.InlineKeyboardButton("⬅️ Головне меню", callback_data="back_main"))

    return markup


def main_menu_inline():
    return inline_buttons([], add_main_menu=True)


def send_text(chat_id, text, **kwargs):
    """
    Надсилає звичайне повідомлення.
    Якщо клавіатура не передана вручну — додає inline-кнопку «Головне меню» під повідомленням.
    """
    if "reply_markup" not in kwargs or kwargs.get("reply_markup") is None:
        kwargs["reply_markup"] = main_menu_inline()

    return bot.send_message(chat_id, text, **kwargs)


def show_screen(chat_id, text, reply_markup=None, message_id=None):
    """
    Показує екран меню.

    Логіка така:
    - якщо користувач просто переходить по inline-меню — редагуємо це саме повідомлення;
    - якщо меню показується не з кнопки або редагування неможливе — надсилаємо нове повідомлення;
    - кнопка «Головне меню» на будь-якому меню повертає саме це повідомлення назад у головне меню.
    """
    if message_id:
        try:
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text=text,
                reply_markup=reply_markup
            )
            return
        except Exception as error:
            if "message is not modified" in str(error).lower():
                return

    send_text(
        chat_id,
        text,
        reply_markup=reply_markup
    )


def save_file_from_telegram(file_id, filename):
    file_info = bot.get_file(file_id)
    downloaded_file = bot.download_file(file_info.file_path)

    file_path = os.path.join(UPLOAD_FOLDER, filename)

    with open(file_path, "wb") as file:
        file.write(downloaded_file)

    return file_path


def calculate_age_mysql_date(mysql_date):
    if isinstance(mysql_date, str):
        birthday = datetime.strptime(mysql_date, "%Y-%m-%d").date()
    else:
        birthday = mysql_date

    today = date.today()

    return today.year - birthday.year - (
        (today.month, today.day) < (birthday.month, birthday.day)
    )




def is_start_command(message):
    return (
        message.content_type == "text"
        and message.text
        and message.text.strip().split()[0].split("@")[0] == "/start"
    )


def restart_to_main_menu(message):
    """
    Якщо користувач написав /start під час введення даних,
    не сприймаємо це як відповідь для заявки/міста/коментаря.
    Очищаємо поточний сценарій і відкриваємо головне меню або стартову реєстрацію.
    """
    chat_id = message.chat.id

    if not is_start_command(message):
        return False

    try:
        bot.clear_step_handler_by_chat_id(chat_id)
    except Exception:
        pass

    temp.pop(chat_id, None)

    user = get_user_by_telegram_id(chat_id)
    if user:
        main_menu(chat_id)
        return True

    temp[chat_id] = {
        "telegram_id": chat_id,
        "username": message.from_user.username
    }

    markup = types.ReplyKeyboardMarkup(
        resize_keyboard=True,
        one_time_keyboard=True
    )
    markup.add(
        types.KeyboardButton(
            "📱 Поділитися номером телефону",
            request_contact=True
        )
    )

    bot.send_message(
        chat_id,
        "👋 Вітаємо!\n\n"
        "Ви відкрили офіційний бот для подання заявок та перегляду заходів для дітей.\n\n"
        "Для початку потрібно підтвердити номер телефону. Це потрібно, щоб менеджер міг звʼязатися з вами щодо заявки.\n\n"
        "Натисніть кнопку нижче та поділіться номером телефону.",
        reply_markup=markup
    )
    return True


def main_menu(chat_id, message_id=None):
    show_screen(
        chat_id,
        "🏛 Головне меню\n\n"
        "Оберіть потрібну дію для продовження роботи з ботом.\n\n"
        "📋 У розділі «Надіслати заявку» ви можете оформити звернення на отримання допомоги. Бот поетапно збере необхідну інформацію, документи та передасть заявку на розгляд менеджеру.\n\n"
        "📂 У розділі «Інше» ви можете переглянути заходи для дітей, перевірити статус уже надісланих заявок, а також змінити особисті дані або інформацію про дітей.",
        reply_markup=inline_buttons([
            ("📋 Надіслати заявку", "menu_application"),
            ("📂 Інше", "menu_other")
        ], add_main_menu=False),
        message_id=message_id
    )

@bot.message_handler(commands=["start"])
def start(message):
    telegram_id = message.chat.id

    try:
        bot.clear_step_handler_by_chat_id(telegram_id)
    except Exception:
        pass

    temp.pop(telegram_id, None)

    user = get_user_by_telegram_id(telegram_id)

    if user:
        main_menu(telegram_id)
        return

    temp[telegram_id] = {
        "telegram_id": telegram_id,
        "username": message.from_user.username
    }

    markup = types.ReplyKeyboardMarkup(
        resize_keyboard=True,
        one_time_keyboard=True
    )

    markup.add(
        types.KeyboardButton(
            "📱 Поділитися номером телефону",
            request_contact=True
        )
    )

    send_text(
        telegram_id,
        "👋 Вітаємо!\n\n"
        "Ви відкрили офіційний бот для подання заявок та перегляду заходів для дітей.\n\n"
        "Для початку потрібно підтвердити номер телефону. Це потрібно, щоб менеджер міг звʼязатися з вами щодо заявки.\n\n"
        "Натисніть кнопку нижче та поділіться номером телефону.",
        reply_markup=markup
    )


@bot.message_handler(content_types=["contact"])
def get_contact(message):
    telegram_id = message.chat.id

    if telegram_id not in temp:
        temp[telegram_id] = {
            "telegram_id": telegram_id,
            "username": message.from_user.username
        }

    temp[telegram_id]["phone"] = message.contact.phone_number

    send_text(
        telegram_id,
        "✅ Номер телефону підтверджено.\n\n"
        "Тепер напишіть, будь ласка, ваше ФІО.\n\n"
        "Якщо не бажаєте вказувати по батькові — напишіть імʼя та прізвище.",
        reply_markup=types.ReplyKeyboardRemove()
    )

    bot.register_next_step_handler_by_chat_id(telegram_id, get_full_name)


def get_full_name(message):
    telegram_id = message.chat.id

    if message.content_type != "text" or not message.text:
        send_text(telegram_id, "❗ Будь ласка, введіть ФІО текстом.")
        bot.register_next_step_handler_by_chat_id(telegram_id, get_full_name)
        return

    full_name = message.text.strip()

    if len(full_name.split()) < 2:
        send_text(
            telegram_id,
            "❗ Вкажіть хоча б імʼя та прізвище.\n\n"
            "Наприклад: Іваненко Марія"
        )
        bot.register_next_step_handler_by_chat_id(telegram_id, get_full_name)
        return

    create_user(
        telegram_id=telegram_id,
        username=temp[telegram_id].get("username"),
        full_name=full_name,
        phone=temp[telegram_id].get("phone")
    )

    temp.pop(telegram_id, None)

    main_menu(telegram_id)


@bot.callback_query_handler(func=lambda call: call.data == "menu_application")
def menu_application(call):
    ack_callback(call)
    chat_id = call.message.chat.id

    show_screen(
        chat_id,
        "📌 Оберіть напрям допомоги\n\n"
        "Після вибору бот поетапно попросить уточнити деталі та додати документи.",
        reply_markup=inline_buttons([
            ("🧺 Гуманітарна допомога", "cat_humanitarian"),
            ("⚖️ Юридична допомога", "cat_legal"),
            ("🤝 Соціальна допомога", "cat_social"),
            ("🏠 Покращення житлових умов", "cat_housing"),
            ("🧠 Психологічна допомога", "cat_psychological"),
            ("⬅️ Головне меню", "back_main")
        ]),
        message_id=call.message.message_id
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("cat_"))
def choose_category(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    user = get_user_by_telegram_id(chat_id)

    categories = {
        "cat_humanitarian": "humanitarian",
        "cat_legal": "legal",
        "cat_social": "social",
        "cat_housing": "housing",
        "cat_psychological": "psychological"
    }

    category_names = {
        "humanitarian": "Гуманітарна допомога",
        "legal": "Юридична допомога",
        "social": "Соціальна допомога",
        "housing": "Покращення житлових умов",
        "psychological": "Психологічна допомога"
    }

    category = categories[call.data]

    temp[chat_id] = {
        "telegram_id": chat_id,
        "full_name": user["full_name"],
        "username": user["username"],
        "phone": user["phone"],
        "city": user["city"],
        "category": category,
        "category_title": category_names[category]
    }

    if call.data == "cat_humanitarian":
        show_screen(
            chat_id,
            "🧺 Гуманітарна допомога\n\n"
            "Оберіть, яка саме допомога вам потрібна.",
            reply_markup=inline_buttons([
                ("👕 Одяг", "sub_clothes"),
                ("🍞 Харчування", "sub_food")
            ]),
            message_id=call.message.message_id
        )

    elif call.data == "cat_social":
        show_screen(
            chat_id,
            "🤝 Соціальна допомога\n\n"
            "Оберіть напрям соціальної підтримки.",
            reply_markup=inline_buttons([
                ("🧩 Адаптація", "sub_adaptation"),
                ("💼 Допомога у працевлаштуванні", "sub_job"),
                ("🇺🇦 Курси української мови", "sub_language")
            ]),
            message_id=call.message.message_id
        )

    elif call.data == "cat_psychological":
        show_screen(
            chat_id,
            "🧠 Психологічна допомога\n\n"
            "Якщо вам потрібна консультація або підтримка, ви можете одразу зателефонувати на гарячу лінію.\n\n"
            "Також ви можете залишити заявку, щоб менеджер звʼязався з вами пізніше.",
            reply_markup=inline_buttons([
                ("📞 Гаряча лінія", "hotline"),
                ("📝 Залишити заявку", "sub_manual")
            ]),
            message_id=call.message.message_id
        )

    else:
        temp[chat_id]["subcategory"] = "Введення вручну"

        show_screen(
            chat_id,
            f"✅ Напрям обрано: {category_names[category]}\n\n"
            "Далі бот попросить вас описати запит окремим повідомленням.",
            reply_markup=main_menu_inline(),
            message_id=call.message.message_id
        )

        send_text(
            chat_id,
            "✍️ Опишіть ваш запит.\n\n"
            "Напишіть коротко, яка саме допомога вам потрібна."
        )

        bot.register_next_step_handler_by_chat_id(chat_id, get_description)

@bot.callback_query_handler(func=lambda call: call.data == "hotline")
def hotline(call):
    ack_callback(call)
    show_screen(
        call.message.chat.id,
        "☎️ Гаряча лінія психологічної підтримки\n\n"
        "Якщо вам потрібна консультація або підтримка, зателефонуйте за номером:\n\n"
        f"{HOTLINE_PHONE_TEXT}\n\n"
        "Натисніть на номер, утримайте його та скопіюйте або відкрийте з телефону.",
        reply_markup=inline_buttons([
            ("📝 Залишити заявку", "sub_manual"),
            ("⬅️ Головне меню", "back_main")
        ]),
        message_id=call.message.message_id
    )
@bot.callback_query_handler(func=lambda call: call.data.startswith("sub_"))
def choose_subcategory(call):
    ack_callback(call)
    chat_id = call.message.chat.id

    subcategories = {
        "sub_clothes": "Одяг",
        "sub_food": "Харчування",
        "sub_adaptation": "Адаптація",
        "sub_job": "Допомога у працевлаштуванні",
        "sub_language": "Курси української мови",
        "sub_manager": "Звʼязок з менеджером",
        "sub_manual": "Описати запит вручну"
    }

    temp[chat_id]["subcategory"] = subcategories[call.data]

    if call.data == "sub_manual":
        show_screen(
            chat_id,
            "✅ Обрано: Описати запит вручну\n\n"
            "Далі бот попросить вас описати запит окремим повідомленням.",
            reply_markup=main_menu_inline(),
            message_id=call.message.message_id
        )

        send_text(chat_id, "✍️ Опишіть ваш запит текстом.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_description)

    elif call.data == "sub_manager":
        temp[chat_id]["description"] = "Користувач хоче звʼязатися з менеджером"

        show_screen(
            chat_id,
            "✅ Обрано: Звʼязок з менеджером\n\n"
            "Далі бот продовжить оформлення заявки окремими повідомленнями.",
            reply_markup=main_menu_inline(),
            message_id=call.message.message_id
        )

        ask_application_city(chat_id)

    else:
        temp[chat_id]["description"] = subcategories[call.data]

        show_screen(
            chat_id,
            f"✅ Обрано: {subcategories[call.data]}\n\n"
            "Далі бот продовжить оформлення заявки окремими повідомленнями.",
            reply_markup=main_menu_inline(),
            message_id=call.message.message_id
        )

        ask_application_city(chat_id)


def get_description(message):
    chat_id = message.chat.id

    if restart_to_main_menu(message):
        return

    if message.content_type != "text" or not message.text:
        send_text(
            chat_id,
            "❗ Будь ласка, опишіть запит текстом."
        )
        bot.register_next_step_handler_by_chat_id(chat_id, get_description)
        return

    temp[chat_id]["description"] = message.text.strip()
    ask_application_city(chat_id)


def ask_application_city(chat_id):
    user = get_user_by_telegram_id(chat_id)

    if user["city"]:
        temp[chat_id]["city"] = user["city"]
        ask_passport(chat_id)
        return

    send_text(
        chat_id,
        "🏙 Вкажіть ваше місто.\n\n"
        "Це потрібно для коректної обробки заявки."
    )

    bot.register_next_step_handler_by_chat_id(chat_id, get_application_city)


def get_application_city(message):
    chat_id = message.chat.id

    if restart_to_main_menu(message):
        return

    if message.content_type != "text" or not message.text:
        send_text(chat_id, "❗ Введіть місто текстом.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_application_city)
        return

    city = message.text.strip()

    temp[chat_id]["city"] = city
    update_user_city(chat_id, city)

    ask_passport(chat_id)


def ask_passport(chat_id):
    send_text(
        chat_id,
        "📄 Паспортні дані\n\n"
        "Надішліть фото лише передньої частини паспорта.\n\n"
        "Фото має бути чітким, без розмиття та зайвих предметів у кадрі."
    )

    bot.register_next_step_handler_by_chat_id(chat_id, get_passport_photo)


def get_passport_photo(message):
    chat_id = message.chat.id

    if restart_to_main_menu(message):
        return

    if message.content_type != "photo":
        send_text(chat_id, "❗ Надішліть саме фото паспорта.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_passport_photo)
        return

    file_id = message.photo[-1].file_id
    filename = f"passport_{chat_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    file_path = save_file_from_telegram(file_id, filename)

    temp[chat_id]["passport_photo_id"] = file_id
    temp[chat_id]["passport_photo_path"] = file_path

    send_text(
        chat_id,
        "📎 Довідка ВПО\n\n"
        "Надішліть фото або файл довідки ВПО."
    )

    bot.register_next_step_handler_by_chat_id(chat_id, get_vpo_certificate)


def get_vpo_certificate(message):
    chat_id = message.chat.id

    if restart_to_main_menu(message):
        return

    if message.content_type == "photo":
        file_id = message.photo[-1].file_id
        filename = f"vpo_{chat_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        file_path = save_file_from_telegram(file_id, filename)

        temp[chat_id]["vpo_certificate_id"] = file_id
        temp[chat_id]["vpo_certificate_type"] = "photo"
        temp[chat_id]["vpo_certificate_path"] = file_path

    elif message.content_type == "document":
        file_id = message.document.file_id
        original_name = message.document.file_name or "document"
        filename = f"vpo_{chat_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{original_name}"
        file_path = save_file_from_telegram(file_id, filename)

        temp[chat_id]["vpo_certificate_id"] = file_id
        temp[chat_id]["vpo_certificate_type"] = "document"
        temp[chat_id]["vpo_certificate_path"] = file_path

    else:
        send_text(chat_id, "❗ Надішліть фото або файл довідки ВПО.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_vpo_certificate)
        return

    ask_comment(chat_id)


def ask_comment(chat_id):
    send_text(
        chat_id,
        "💬 Додатковий коментар\n\n"
        "Можете залишити додаткову інформацію для менеджера або пропустити цей крок.",
        reply_markup=inline_buttons([
            ("➡️ Пропустити коментар", "skip_comment")
        ])
    )

    bot.register_next_step_handler_by_chat_id(chat_id, get_comment)


@bot.callback_query_handler(func=lambda call: call.data == "skip_comment")
def skip_comment(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    temp[chat_id]["comment"] = "Без коментаря"

    bot.clear_step_handler_by_chat_id(chat_id)
    show_application(chat_id)


def get_comment(message):
    chat_id = message.chat.id

    if restart_to_main_menu(message):
        return

    if message.content_type != "text" or not message.text:
        temp[chat_id]["comment"] = "Без коментаря"
    else:
        temp[chat_id]["comment"] = message.text.strip()

    show_application(chat_id)


def show_application(chat_id):
    data = temp[chat_id]

    bot.send_photo(
        chat_id,
        data["passport_photo_id"],
        caption="📄 Фото паспорта, додане до заявки"
    )

    if data["vpo_certificate_type"] == "photo":
        bot.send_photo(
            chat_id,
            data["vpo_certificate_id"],
            caption="📎 Довідка ВПО, додана до заявки"
        )
    else:
        bot.send_document(
            chat_id,
            data["vpo_certificate_id"],
            caption="📎 Довідка ВПО, додана до заявки"
        )

    username = f"@{data['username']}" if data.get("username") else "Не вказано"

    text = (
        "📋 Попередній перегляд заявки\n\n"
        f"👤 ФІО: {data['full_name']}\n"
        f"🔗 Username: {username}\n"
        f"📞 Телефон: {data['phone']}\n"
        f"📌 Напрям: {data['category_title']}\n"
        f"🔹 Уточнення: {data['subcategory']}\n"
        f"📝 Опис: {data['description']}\n"
        f"🏙 Місто: {data['city']}\n"
        f"💬 Коментар: {data['comment']}\n\n"
        "Якщо все правильно — підтвердіть надсилання заявки."
    )

    send_text(
        chat_id,
        text,
        reply_markup=inline_buttons([
            ("✅ Надіслати заявку", "confirm_send"),
            ("❌ Скасувати", "cancel_application")
        ])
    )


@bot.callback_query_handler(func=lambda call: call.data == "confirm_send")
def confirm_send(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    data = temp[chat_id]

    application_id = create_application(
        telegram_id=chat_id,
        category=data["category"],
        subcategory=data["subcategory"],
        description=data["description"],
        city=data["city"],
        passport_photo=data["passport_photo_path"],
        vpo_certificate=data["vpo_certificate_path"],
        comment=data["comment"]
    )

    temp.pop(chat_id, None)

    send_text(
        chat_id,
        f"✅ Заявку №{application_id} успішно надіслано.\n\n"
        "Ваше звернення передано на розгляд менеджеру.\n\n"
        "Перевірити статус можна в розділі:\n"
        "📂 Інше → 📌 Статус заявки"
    )

    main_menu(chat_id)


@bot.callback_query_handler(func=lambda call: call.data == "cancel_application")
def cancel_application(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    temp.pop(chat_id, None)
    bot.clear_step_handler_by_chat_id(chat_id)

    send_text(chat_id, "❌ Заявку скасовано.")
    main_menu(chat_id)


@bot.callback_query_handler(func=lambda call: call.data == "menu_other")
def menu_other(call):
    ack_callback(call)
    chat_id = call.message.chat.id

    show_screen(
        chat_id,
        "📂 Інше\n\n"
        "У цьому розділі можна переглянути заходи для дітей, перевірити статус заявки або змінити дані.",
        reply_markup=inline_buttons([
            ("📌 Статус заявки", "menu_application_status"),
            ("🎭 Події Фонду", "menu_events"),
            ("👤 Мої дані", "menu_my_data"),
            ("👶 Дані дітей", "menu_children"),
            ("⬅️ Головне меню", "back_main")
        ]),
        message_id=call.message.message_id
    )


@bot.callback_query_handler(func=lambda call: call.data == "menu_application_status")
def menu_application_status(call):
    ack_callback(call)
    chat_id = call.message.chat.id

    applications = get_user_applications(chat_id)

    if not applications:
        show_screen(
            chat_id,
            "📌 Статус заявки\n\n"
            "У вас поки що немає надісланих заявок.",
            reply_markup=inline_buttons([
                ("📋 Надіслати заявку", "menu_application"),
                ("📂 Інше", "menu_other")
            ]),
            message_id=call.message.message_id
        )
        return

    status_names = {
        "new": "Нова",
        "processing": "В обробці",
        "approved": "Погоджено",
        "declined": "Відмовлено",
        "completed": "Завершено"
    }

    category_names = {
        "humanitarian": "Гуманітарна допомога",
        "legal": "Юридична допомога",
        "social": "Соціальна допомога",
        "housing": "Покращення житлових умов",
        "psychological": "Психологічна допомога"
    }

    text = "📌 Статус ваших заявок\n\n"

    for app in applications:
        status = status_names.get(app["status"], app["status"])
        category = category_names.get(app["category"], app["category"])

        text += (
            f"🆔 Заявка №{app['id']}\n"
            f"📌 Категорія: {category}\n"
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
            ("🔄 Оновити статус", "menu_application_status")
        ]),
        message_id=call.message.message_id
    )


@bot.callback_query_handler(func=lambda call: call.data == "menu_events")
def menu_events(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    user = get_user_by_telegram_id(chat_id)

    if not user["city"]:
        send_text(
            chat_id,
            "🏙 Для підбору заходів потрібно вказати місто.\n\n"
            "Напишіть ваше місто."
        )
        bot.register_next_step_handler_by_chat_id(chat_id, save_city_for_events)
        return

    children = get_children(chat_id)

    if not children:
        send_text(
            chat_id,
            "👶 Для підбору заходів потрібно додати дітей.\n\n"
            "Скільки у вас дітей?"
        )
        bot.register_next_step_handler_by_chat_id(chat_id, get_children_count)
        return

    show_events(chat_id, call.message.message_id)


def save_city_for_events(message):
    chat_id = message.chat.id

    if restart_to_main_menu(message):
        return

    if message.content_type != "text" or not message.text:
        send_text(chat_id, "❗ Введіть місто текстом.")
        bot.register_next_step_handler_by_chat_id(chat_id, save_city_for_events)
        return

    update_user_city(chat_id, message.text.strip())

    send_text(chat_id, "✅ Місто збережено.\n\nСкільки у вас дітей?")
    bot.register_next_step_handler_by_chat_id(chat_id, get_children_count)


def get_children_count(message):
    chat_id = message.chat.id

    if restart_to_main_menu(message):
        return

    if message.content_type != "text" or not message.text:
        send_text(chat_id, "❗ Введіть кількість дітей числом.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_children_count)
        return

    try:
        count = int(message.text.strip())
        if count <= 0:
            raise ValueError
    except ValueError:
        send_text(chat_id, "❗ Введіть кількість дітей числом більше 0.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_children_count)
        return

    temp[chat_id] = {
        "children_count": count,
        "current_child": 1
    }

    send_text(chat_id, "👶 Вкажіть імʼя дитини №1.")
    bot.register_next_step_handler_by_chat_id(chat_id, get_child_name)


def get_child_name(message):
    chat_id = message.chat.id

    if restart_to_main_menu(message):
        return

    if message.content_type != "text" or not message.text:
        send_text(chat_id, "❗ Введіть імʼя дитини текстом.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_child_name)
        return

    temp[chat_id]["child_name"] = message.text.strip()

    send_text(
        chat_id,
        "📅 Вкажіть дату народження дитини.\n\n"
        "Формат: ДД.ММ.РРРР\n"
        "Наприклад: 15.04.2018"
    )

    bot.register_next_step_handler_by_chat_id(chat_id, get_child_birth_date)


def get_child_birth_date(message):
    chat_id = message.chat.id

    if restart_to_main_menu(message):
        return

    if message.content_type != "text" or not message.text:
        send_text(chat_id, "❗ Введіть дату народження текстом у форматі ДД.ММ.РРРР.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_child_birth_date)
        return

    birth_date_text = message.text.strip()

    try:
        birth_date = datetime.strptime(birth_date_text, "%d.%m.%Y").date()
    except ValueError:
        send_text(chat_id, "❗ Невірний формат. Введіть дату у форматі ДД.ММ.РРРР.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_child_birth_date)
        return

    age = calculate_age_mysql_date(birth_date)

    if age < 0:
        send_text(chat_id, "❗ Дата народження не може бути в майбутньому.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_child_birth_date)
        return

    if age > 18:
        send_text(
            chat_id,
            "❗ Заходи доступні тільки для дітей до 18 років.\n\n"
            "Будь ласка, вкажіть дані дитини, якій ще не виповнилося 18 років."
        )
        bot.register_next_step_handler_by_chat_id(chat_id, get_child_birth_date)
        return

    add_child(
        telegram_id=chat_id,
        full_name=temp[chat_id]["child_name"],
        birth_date=birth_date.strftime("%Y-%m-%d")
    )

    current = temp[chat_id]["current_child"]
    total = temp[chat_id]["children_count"]

    if current < total:
        temp[chat_id]["current_child"] += 1
        send_text(chat_id, f"👶 Вкажіть імʼя дитини №{temp[chat_id]['current_child']}.")
        bot.register_next_step_handler_by_chat_id(chat_id, get_child_name)
    else:
        temp.pop(chat_id, None)

        send_text(
            chat_id,
            "✅ Дані дітей збережено.\n\n"
            "Тепер можна переглянути доступні заходи."
        )

        show_events(chat_id)


def show_events(chat_id, message_id=None):
    user = get_user_by_telegram_id(chat_id)
    children = get_children(chat_id)

    text = f"🎭 Заходи для дітей\n\nМісто: {user['city']}\n\n"

    for child in children:
        age = calculate_age_mysql_date(child["birth_date"])

        if age > 18:
            continue

        text += f"👶 {child['full_name']}, {age} років:\n"

        events = get_events_by_city_and_age(user["city"], age)

        if not events:
            text += "Наразі немає доступних заходів.\n\n"
            continue

        for event in events:
            text += (
                f"• {event['title']}\n"
                f"Дата: {event['event_date']}\n"
                f"Вік: {event['min_age']}-{event['max_age']}\n"
                f"Опис: {event['description']}\n\n"
            )

    show_screen(
        chat_id,
        text,
        reply_markup=inline_buttons([
            ("🔄 Оновити", "menu_events"),
            ("📂 Інше", "menu_other"),
            ("⬅️ Головне меню", "back_main")
        ]),
        message_id=message_id
    )


@bot.callback_query_handler(func=lambda call: call.data == "menu_my_data")
def menu_my_data(call):
    ack_callback(call)
    user = get_user_by_telegram_id(call.message.chat.id)

    city = user["city"] if user["city"] else "Не вказано"
    username = f"@{user['username']}" if user["username"] else "Не вказано"

    show_screen(
        call.message.chat.id,
        "👤 Мої дані\n\n"
        f"ФІО: {user['full_name']}\n"
        f"Телефон: {user['phone']}\n"
        f"Username: {username}\n"
        f"Місто: {city}",
        reply_markup=inline_buttons([
            ("✏️ Змінити ФІО", "edit_name"),
            ("🏙 Змінити місто", "edit_city"),
            ("📂 Інше", "menu_other")
        ]),
        message_id=call.message.message_id
    )


@bot.callback_query_handler(func=lambda call: call.data == "edit_name")
def edit_name(call):
    ack_callback(call)
    send_text(
        call.message.chat.id,
        "Напишіть нове ФІО.\n\n"
        "Мінімум — імʼя та прізвище."
    )
    bot.register_next_step_handler_by_chat_id(call.message.chat.id, save_new_name)


def save_new_name(message):
    chat_id = message.chat.id

    if restart_to_main_menu(message):
        return

    if message.content_type != "text" or not message.text:
        send_text(chat_id, "❗ Введіть ФІО текстом.")
        bot.register_next_step_handler_by_chat_id(chat_id, save_new_name)
        return

    full_name = message.text.strip()

    if len(full_name.split()) < 2:
        send_text(chat_id, "❗ Вкажіть хоча б імʼя та прізвище.")
        bot.register_next_step_handler_by_chat_id(chat_id, save_new_name)
        return

    update_user_name(chat_id, full_name)

    send_text(chat_id, "✅ ФІО оновлено.")
    main_menu(chat_id)


@bot.callback_query_handler(func=lambda call: call.data == "edit_city")
def edit_city(call):
    ack_callback(call)
    send_text(call.message.chat.id, "Напишіть нове місто.")
    bot.register_next_step_handler_by_chat_id(call.message.chat.id, save_new_city)


def save_new_city(message):
    chat_id = message.chat.id

    if restart_to_main_menu(message):
        return

    if message.content_type != "text" or not message.text:
        send_text(chat_id, "❗ Введіть місто текстом.")
        bot.register_next_step_handler_by_chat_id(chat_id, save_new_city)
        return

    update_user_city(chat_id, message.text.strip())

    send_text(chat_id, "✅ Місто оновлено.")
    main_menu(chat_id)


@bot.callback_query_handler(func=lambda call: call.data == "menu_children")
def menu_children(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    children = get_children(chat_id)

    text = "👶 Дані дітей\n\n"

    if not children:
        text += "Дані дітей ще не додані."
    else:
        for child in children:
            age = calculate_age_mysql_date(child["birth_date"])
            text += f"{child['id']}. {child['full_name']}, {child['birth_date']}, {age} років\n"

    show_screen(
        chat_id,
        text,
        reply_markup=inline_buttons([
            ("➕ Додати дитину", "add_child"),
            ("🗑 Видалити дитину", "delete_child"),
            ("📂 Інше", "menu_other")
        ]),
        message_id=call.message.message_id
    )


@bot.callback_query_handler(func=lambda call: call.data == "add_child")
def add_child_start(call):
    ack_callback(call)
    chat_id = call.message.chat.id

    temp[chat_id] = {
        "children_count": 1,
        "current_child": 1
    }

    send_text(chat_id, "👶 Вкажіть імʼя дитини.")
    bot.register_next_step_handler_by_chat_id(chat_id, get_child_name)


@bot.callback_query_handler(func=lambda call: call.data == "delete_child")
def delete_child_start(call):
    ack_callback(call)
    send_text(
        call.message.chat.id,
        "Напишіть номер дитини, яку потрібно видалити.\n\n"
        "Номер відображається у списку дітей."
    )
    bot.register_next_step_handler_by_chat_id(call.message.chat.id, delete_child_by_id)


def delete_child_by_id(message):
    chat_id = message.chat.id

    if restart_to_main_menu(message):
        return

    if message.content_type != "text" or not message.text:
        send_text(chat_id, "❗ Введіть номер дитини числом.")
        bot.register_next_step_handler_by_chat_id(chat_id, delete_child_by_id)
        return

    try:
        child_id = int(message.text.strip())
        delete_child(child_id, chat_id)
        send_text(chat_id, "✅ Дитину видалено.")
    except ValueError:
        send_text(chat_id, "❗ Введіть номер числом.")

    main_menu(chat_id)


@bot.callback_query_handler(func=lambda call: call.data == "back_main")
def back_main(call):
    ack_callback(call)
    chat_id = call.message.chat.id
    bot.clear_step_handler_by_chat_id(chat_id)
    temp.pop(chat_id, None)
    main_menu(chat_id, call.message.message_id)


@bot.message_handler(func=lambda message: True)
def unknown(message):
    send_text(message.chat.id, "Для початку роботи натисніть /start.")


while True:
    try:
        print("Бот запущено...")
        bot.infinity_polling(
            timeout=60,
            long_polling_timeout=60,
            skip_pending=True
        )
    except requests.exceptions.ConnectionError:
        print("Втрачено зʼєднання з Telegram. Повтор через 5 секунд...")
        time.sleep(5)
    except Exception as e:
        print(f"Помилка: {e}")
        time.sleep(5)