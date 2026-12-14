CREATE TABLE IF NOT EXISTS animal_bot_users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    telegram_id BIGINT NOT NULL UNIQUE,
    username VARCHAR(255),
    phone VARCHAR(50),
    full_name VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS animal_applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    telegram_id BIGINT NOT NULL,
    username VARCHAR(255),
    phone VARCHAR(50),
    full_name VARCHAR(255) NOT NULL,
    shelter_name VARCHAR(255),
    category ENUM('treatment', 'volunteers', 'shelter_equipment', 'food_supplies', 'legal') NOT NULL,
    category_title VARCHAR(255) NOT NULL,
    request_text TEXT NOT NULL,
    photo_path VARCHAR(500),
    photo_file_id VARCHAR(500),
    status ENUM('new', 'processing', 'approved', 'declined', 'completed') DEFAULT 'new',
    decline_reason TEXT,
    manager_comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES animal_bot_users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS animal_application_status_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    application_id INT NOT NULL,
    old_status VARCHAR(50),
    new_status VARCHAR(50) NOT NULL,
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (application_id) REFERENCES animal_applications(id) ON DELETE CASCADE
);
