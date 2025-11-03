-- Create database and tables for the Login-app
-- Run this using MySQL Workbench or the mysql client:
-- mysql -u root -p < db_init.sql

CREATE DATABASE IF NOT EXISTS `ream-db` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `ream-db`;

-- table used by the original login() in app.py
CREATE TABLE IF NOT EXISTS `login` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `username` VARCHAR(100) NOT NULL UNIQUE,
  `password` VARCHAR(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- separate users table used for messages and admin listing
CREATE TABLE IF NOT EXISTS `users` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `username` VARCHAR(100) NOT NULL UNIQUE,
  `email` VARCHAR(255),
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- messages table
CREATE TABLE IF NOT EXISTS `messages` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `user_id` INT NOT NULL,
  `message` TEXT NOT NULL,
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Example data: a simple login user and application user
INSERT IGNORE INTO login (username, password) VALUES ('testuser', 'testpass');
INSERT IGNORE INTO users (username, email) VALUES ('testuser', 'testuser@example.com');

-- example message (adjust user id if needed)
INSERT INTO messages (user_id, message)
SELECT id, 'Hello from testuser' FROM users WHERE username='testuser' LIMIT 1;

-- products table
CREATE TABLE IF NOT EXISTS `products` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(255) NOT NULL,
  `price` DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  `image` VARCHAR(255),
  `icon` VARCHAR(128),
  `description` TEXT,
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- sample products
INSERT IGNORE INTO products (name, price, image, icon, description) VALUES
('Smartphone XYZ', 499.99, 'product1.jpg', 'fa-mobile-screen', 'Powerful smartphone with long battery life'),
('Smartphone IOS', 199.99, 'p1.jpg', 'fa-mobile', 'Sleek smartphone with crisp display'),
('Smartphone OD', 149.99, 'p2.jpg', 'fa-clock', 'Affordable phone with solid performance'),
('Ipad phone 15"', 999.99, 'p3.jpg', 'fa-tablet', 'Large screen tablet-phone hybrid'),
('Noise Cancelling Headphones', 199.99, 'product2.jpg', 'fa-headphones', 'Top-quality noise cancelling headphones'),
('Wireless Headphones', 129.99, 'a1.jpg', 'fa-headset', 'Lightweight wireless headset'),
('Smartwatch Alpha', 149.99, 'w1.jpg', 'fa-watch-smart', 'Stylish smartwatch with fitness tracking'),
('Wireless Headphones', 129.99, 'a1.jpg', 'fa-headset', 'Lightweight wireless headset'),
('Smartphone OD', 149.99, 'p2.jpg', 'fa-clock', 'Affordable phone with solid performance'),
('Laptop Pro 15"', 999.99, 'product4.jpg', 'fa-laptop', 'High performance laptop for pros');
