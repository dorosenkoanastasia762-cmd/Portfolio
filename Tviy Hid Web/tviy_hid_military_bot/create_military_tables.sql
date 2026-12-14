-- Виконай у своїй існуючій базі.
-- Якщо база називається не relief_fund, заміни назву нижче.

USE relief_fund;

CREATE TABLE IF NOT EXISTS military_bot_users (
    id INT AUTO_INCREMENT PRIMARY KEY,

    telegram_id BIGINT NOT NULL UNIQUE,
    username VARCHAR(100),
    phone VARCHAR(20),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS military_applications (
    id INT AUTO_INCREMENT PRIMARY KEY,

    user_id INT,
    telegram_id BIGINT NOT NULL,

    username VARCHAR(100),
    phone VARCHAR(20),
    full_name VARCHAR(255),

    category ENUM(
        'material',
        'medical',
        'psychological',
        'prosthetics',
        'protective'
    ) NOT NULL,

    category_title VARCHAR(255),
    subcategory VARCHAR(255),

    request_text TEXT NOT NULL,

    certificate_file_path VARCHAR(500),
    certificate_file_id VARCHAR(500),
    certificate_file_type VARCHAR(50),

    status ENUM(
        'new',
        'processing',
        'approved',
        'declined',
        'completed'
    ) DEFAULT 'new',

    decline_reason TEXT,
    manager_comment TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES military_bot_users(id)
        ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS military_application_status_history (
    id INT AUTO_INCREMENT PRIMARY KEY,

    application_id INT NOT NULL,

    old_status VARCHAR(50),
    new_status VARCHAR(50) NOT NULL,

    comment TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (application_id)
        REFERENCES military_applications(id)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS military_application_manager (
    id INT AUTO_INCREMENT PRIMARY KEY,

    application_id INT NOT NULL,
    manager_id INT,

    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (application_id)
        REFERENCES military_applications(id)
        ON DELETE CASCADE,

    FOREIGN KEY (manager_id)
        REFERENCES managers(id)
        ON DELETE SET NULL
);
