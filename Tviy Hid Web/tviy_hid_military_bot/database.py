import mysql.connector
from config import DB_CONFIG


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def get_user_by_telegram_id(telegram_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM military_bot_users WHERE telegram_id = %s", (telegram_id,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user


def create_user(telegram_id, username, phone):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO military_bot_users (telegram_id, username, phone)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE
            username = VALUES(username),
            phone = VALUES(phone)
    """, (telegram_id, username, phone))
    conn.commit()
    cursor.close()
    conn.close()


def create_military_application(
    telegram_id,
    category,
    category_title,
    subcategory,
    request_text,
    full_name,
    certificate_file_path=None,
    certificate_file_id=None,
    certificate_file_type=None
):
    user = get_user_by_telegram_id(telegram_id)
    user_id = user["id"] if user else None

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO military_applications (
            user_id, telegram_id, username, phone, full_name,
            category, category_title, subcategory, request_text,
            certificate_file_path, certificate_file_id, certificate_file_type,
            status
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'new')
    """, (
        user_id,
        telegram_id,
        user.get("username") if user else None,
        user.get("phone") if user else None,
        full_name,
        category,
        category_title,
        subcategory,
        request_text,
        certificate_file_path,
        certificate_file_id,
        certificate_file_type
    ))
    application_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO military_application_status_history (
            application_id, old_status, new_status, comment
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
        SELECT id, category_title, subcategory, request_text, status,
               decline_reason, manager_comment, created_at, updated_at
        FROM military_applications
        WHERE telegram_id = %s
        ORDER BY created_at DESC
    """, (telegram_id,))
    applications = cursor.fetchall()
    cursor.close()
    conn.close()
    return applications
