import mysql.connector
from config import DB_CONFIG


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def get_user_by_telegram_id(telegram_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM users WHERE telegram_id = %s",
        (telegram_id,)
    )

    user = cursor.fetchone()

    cursor.close()
    conn.close()

    return user


def get_user_id_by_telegram_id(telegram_id):
    user = get_user_by_telegram_id(telegram_id)
    return user["id"] if user else None


def create_user(telegram_id, username, full_name, phone):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO users (telegram_id, username, full_name, phone)
        VALUES (%s, %s, %s, %s)
    """, (telegram_id, username, full_name, phone))

    conn.commit()
    cursor.close()
    conn.close()


def update_user_city(telegram_id, city):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE users
        SET city = %s
        WHERE telegram_id = %s
    """, (city, telegram_id))

    conn.commit()
    cursor.close()
    conn.close()


def update_user_name(telegram_id, full_name):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE users
        SET full_name = %s
        WHERE telegram_id = %s
    """, (full_name, telegram_id))

    conn.commit()
    cursor.close()
    conn.close()


def add_child(telegram_id, full_name, birth_date):
    user_id = get_user_id_by_telegram_id(telegram_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO children (user_id, full_name, birth_date)
        VALUES (%s, %s, %s)
    """, (user_id, full_name, birth_date))

    conn.commit()
    cursor.close()
    conn.close()


def get_children(telegram_id):
    user_id = get_user_id_by_telegram_id(telegram_id)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM children
        WHERE user_id = %s
        ORDER BY id ASC
    """, (user_id,))

    children = cursor.fetchall()

    cursor.close()
    conn.close()

    return children


def delete_child(child_id, telegram_id):
    user_id = get_user_id_by_telegram_id(telegram_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM children
        WHERE id = %s AND user_id = %s
    """, (child_id, user_id))

    conn.commit()
    cursor.close()
    conn.close()


def create_application(
    telegram_id,
    category,
    subcategory,
    description,
    city,
    passport_photo,
    vpo_certificate,
    comment
):
    user_id = get_user_id_by_telegram_id(telegram_id)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO applications (
            user_id,
            category,
            subcategory,
            description,
            city,
            passport_photo,
            vpo_certificate,
            comment,
            status
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'new')
    """, (
        user_id,
        category,
        subcategory,
        description,
        city,
        passport_photo,
        vpo_certificate,
        comment
    ))

    application_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO application_status_history (
            application_id,
            old_status,
            new_status,
            comment
        )
        VALUES (%s, NULL, 'new', 'Заявку створено користувачем')
    """, (application_id,))

    conn.commit()
    cursor.close()
    conn.close()

    return application_id


def get_events_by_city_and_age(city, age):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM events
        WHERE LOWER(city) = LOWER(%s)
        AND min_age <= %s
        AND max_age >= %s
        ORDER BY event_date ASC
    """, (city, age, age))

    events = cursor.fetchall()

    cursor.close()
    conn.close()

    return events


def get_user_applications(telegram_id):
    user_id = get_user_id_by_telegram_id(telegram_id)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            id,
            category,
            subcategory,
            description,
            status,
            decline_reason,
            manager_comment,
            created_at,
            updated_at
        FROM applications
        WHERE user_id = %s
        ORDER BY created_at DESC
    """, (user_id,))

    applications = cursor.fetchall()

    cursor.close()
    conn.close()

    return applications