import mysql.connector
from config import DB_CONFIG


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def get_user_by_telegram_id(telegram_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM animal_bot_users WHERE telegram_id = %s", (telegram_id,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user


def create_user(telegram_id, username, phone):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO animal_bot_users (telegram_id, username, phone)
        VALUES (%s, %s, %s)
    """, (telegram_id, username, phone))
    conn.commit()
    cursor.close()
    conn.close()


def update_user_full_name(telegram_id, full_name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE animal_bot_users
        SET full_name = %s
        WHERE telegram_id = %s
    """, (full_name, telegram_id))
    conn.commit()
    cursor.close()
    conn.close()


def create_animal_application(
    telegram_id,
    category,
    category_title,
    request_text,
    full_name,
    shelter_name,
    photo_path=None,
    photo_file_id=None
):
    user = get_user_by_telegram_id(telegram_id)
    user_id = user["id"] if user else None

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO animal_applications (
            user_id,
            telegram_id,
            username,
            phone,
            full_name,
            shelter_name,
            category,
            category_title,
            request_text,
            photo_path,
            photo_file_id,
            status
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'new')
    """, (
        user_id,
        telegram_id,
        user.get("username") if user else None,
        user.get("phone") if user else None,
        full_name,
        shelter_name,
        category,
        category_title,
        request_text,
        photo_path,
        photo_file_id
    ))
    application_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO animal_application_status_history (
            application_id,
            old_status,
            new_status,
            comment
        )
        VALUES (%s, NULL, 'new', 'Запит створено користувачем')
    """, (application_id,))

    conn.commit()
    cursor.close()
    conn.close()
    return application_id


def get_user_applications(telegram_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT id, category_title, request_text, shelter_name, status,
               decline_reason, manager_comment, created_at, updated_at
        FROM animal_applications
        WHERE telegram_id = %s
        ORDER BY created_at DESC
    """, (telegram_id,))
    applications = cursor.fetchall()
    cursor.close()
    conn.close()
    return applications
