import mysql.connector
from config import DB_CONFIG


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def get_user_by_telegram_id(telegram_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM children_bot_users WHERE telegram_id = %s",
        (telegram_id,)
    )

    user = cursor.fetchone()

    cursor.close()
    conn.close()

    return user


def create_user(telegram_id, username, phone):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO children_bot_users (telegram_id, username, phone)
        VALUES (%s, %s, %s)
    """, (telegram_id, username, phone))

    conn.commit()
    cursor.close()
    conn.close()


def create_children_application(
    telegram_id,
    category,
    category_title,
    subcategory,
    description,
    city,
    passport_data,
    passport_file_path=None,
    passport_file_id=None,
    passport_file_type=None,
    medical_file_path=None,
    medical_file_id=None
):
    user = get_user_by_telegram_id(telegram_id)
    user_id = user["id"] if user else None

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO children_applications (
            user_id,
            telegram_id,
            username,
            phone,
            category,
            category_title,
            subcategory,
            description,
            city,
            passport_data,
            passport_file_path,
            passport_file_id,
            passport_file_type,
            medical_file_path,
            medical_file_id,
            status
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'new')
    """, (
        user_id,
        telegram_id,
        user.get("username") if user else None,
        user.get("phone") if user else None,
        category,
        category_title,
        subcategory,
        description,
        city,
        passport_data,
        passport_file_path,
        passport_file_id,
        passport_file_type,
        medical_file_path,
        medical_file_id
    ))

    application_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO children_application_status_history (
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
        SELECT
            id,
            category_title,
            subcategory,
            description,
            city,
            status,
            decline_reason,
            manager_comment,
            created_at,
            updated_at
        FROM children_applications
        WHERE telegram_id = %s
        ORDER BY created_at DESC
    """, (telegram_id,))

    applications = cursor.fetchall()

    cursor.close()
    conn.close()

    return applications


def get_education_programs(city, age, interests):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM children_education_programs
        WHERE active = TRUE
        AND LOWER(city) = LOWER(%s)
        AND age_from <= %s
        AND age_to >= %s
        AND (
            LOWER(interests) LIKE LOWER(%s)
            OR LOWER(title) LIKE LOWER(%s)
            OR LOWER(description) LIKE LOWER(%s)
        )
        ORDER BY created_at DESC
    """, (
        city,
        age,
        age,
        f"%{interests}%",
        f"%{interests}%",
        f"%{interests}%"
    ))

    programs = cursor.fetchall()

    cursor.close()
    conn.close()

    return programs
