-- Виконай цей SQL у своїй існуючій базі даних.
-- Якщо назва бази не relief_fund — заміни її нижче.

USE relief_fund;

ALTER TABLE children_applications
    ADD COLUMN category_title VARCHAR(255) NOT NULL AFTER category;

ALTER TABLE children_applications
    ADD COLUMN passport_file_path VARCHAR(500) AFTER passport_data;

ALTER TABLE children_applications
    ADD COLUMN passport_file_id VARCHAR(500) AFTER passport_file_path;

ALTER TABLE children_applications
    ADD COLUMN passport_file_type VARCHAR(50) AFTER passport_file_id;

ALTER TABLE children_applications
    ADD COLUMN medical_file_path VARCHAR(500) AFTER passport_file_type;

ALTER TABLE children_applications
    ADD COLUMN medical_file_id VARCHAR(500) AFTER medical_file_path;
