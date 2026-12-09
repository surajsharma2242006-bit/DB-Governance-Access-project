CREATE DATABASE IF NOT EXISTS db_access_governance;
USE db_access_governance;

CREATE TABLE IF NOT EXISTS departments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    description VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(30) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Active',
    department_id INT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(id)
);

CREATE TABLE IF NOT EXISTS `databases` (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    db_type VARCHAR(50) NOT NULL,
    environment VARCHAR(30) NOT NULL,
    owner VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Active',
    description VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS access_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    database_id INT NOT NULL,
    permission VARCHAR(30) NOT NULL,
    reason VARCHAR(255),
    status VARCHAR(20) NOT NULL DEFAULT 'Pending',
    requested_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    reviewed_at DATETIME,
    expiry_date DATE,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (database_id) REFERENCES `databases`(id)
);

CREATE TABLE IF NOT EXISTS access_grants (
    id INT AUTO_INCREMENT PRIMARY KEY,
    request_id INT,
    user_id INT NOT NULL,
    database_id INT NOT NULL,
    permission VARCHAR(30) NOT NULL,
    grant_type VARCHAR(30) NOT NULL DEFAULT 'Permanent',
    status VARCHAR(20) NOT NULL DEFAULT 'Active',
    granted_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    expiry_date DATE,
    FOREIGN KEY (request_id) REFERENCES access_requests(id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (database_id) REFERENCES `databases`(id)
);

CREATE TABLE IF NOT EXISTS security_risks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    risk_type VARCHAR(80) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Open',
    description VARCHAR(255),
    detected_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    action VARCHAR(100) NOT NULL,
    actor VARCHAR(100) NOT NULL,
    details VARCHAR(255),
    status VARCHAR(20) NOT NULL DEFAULT 'Success',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
