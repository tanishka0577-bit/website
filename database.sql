-- GT Form Wheels Database Setup Script for XAMPP MySQL

CREATE DATABASE IF NOT EXISTS `wheels_db` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `wheels_db`;

-- 1. Create Wheels Table
CREATE TABLE IF NOT EXISTS `wheels` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(255) NOT NULL,
  `category` VARCHAR(100),
  `image_url` VARCHAR(500),
  `description` TEXT,
  `size` VARCHAR(100),
  `finishes` VARCHAR(255),
  `price` DECIMAL(10, 2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. Create Services Table
CREATE TABLE IF NOT EXISTS `services` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `icon` VARCHAR(50),
  `title` VARCHAR(255) NOT NULL,
  `description` TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. Create Contact Info Table
CREATE TABLE IF NOT EXISTS `contact_info` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `support_email` VARCHAR(255),
  `office_address` TEXT,
  `phone` VARCHAR(50)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Create Registrations Table
CREATE TABLE IF NOT EXISTS `registrations` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(255) NOT NULL,
  `email` VARCHAR(255) NOT NULL,
  `phone` VARCHAR(100) NOT NULL,
  `password` VARCHAR(255) NOT NULL,
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------
-- SEED DATA (INITIAL INSERTIONS)
-- --------------------------------------------------------

-- Seed Wheels Catalog
INSERT INTO `wheels` (`name`, `category`, `image_url`, `description`, `size`, `finishes`, `price`) VALUES
('GT-F1 Flow Form', 'Flow Formed', 'https://images.unsplash.com/photo-1549399542-7e3f8b79c341?auto=format&fit=crop&w=600&q=80', 'Ultra-lightweight flow-formed performance alloy engineered for sport sedans and track performance.', '19", 20"', 'Matte Black, Liquid Bronze', 349.99),
('GT-S2 Concave', 'Signature Series', 'https://images.unsplash.com/photo-1611245053779-e5015b7c0ff7?auto=format&fit=crop&w=600&q=80', 'Multi-spoke premium luxury alloy featuring a deep concave profile and hand-brushed finish.', '18", 19", 20"', 'Hyper Silver, Satin Black', 389.99),
('GT-R5 Monoblock', 'Racing Series', 'https://images.unsplash.com/photo-1580273916550-e323be2ae537?auto=format&fit=crop&w=600&q=80', 'Track-inspired monoblock design offering exceptional brake clearance and high-speed stability.', '19"', 'Gloss Gold, Gunmetal Grey', 429.99),
('GT-X8 Offroad', 'SUV & Truck', 'https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?auto=format&fit=crop&w=600&q=80', 'Heavy-duty load-rated design tailored for luxury SUVs and adventure vehicles requiring ultimate durability.', '20", 21", 22"', 'Satin Graphite, Gloss Black', 499.99)
ON DUPLICATE KEY UPDATE id=id;

-- Seed Services Info
INSERT INTO `services` (`icon`, `title`, `description`) VALUES
('🛠️', 'Precision Fitment', 'State-of-the-art mounting, high-speed 3D wheel balancing, and custom alignment tailored to your vehicle''s specific geometry.'),
('🎨', 'Custom Finishes', 'Personalize your alloys with premium durable powder coatings, custom paint matches, and high-gloss clear finishes.'),
('🏎️', 'Chassis Tuning', 'Upgrade your vehicle with coilovers, lowering springs, performance brake kits, and spacers designed to optimize your new wheel fitment.')
ON DUPLICATE KEY UPDATE id=id;

-- Seed Contact Details
INSERT INTO `contact_info` (`support_email`, `office_address`, `phone`) VALUES
('info@gtformwheels.com', '123 Alloys Blvd, Performance District, Wellness City 90210', '+1 (202) 555-0199')
ON DUPLICATE KEY UPDATE id=id;
