CREATE DATABASE IF NOT EXISTS local_employment_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE local_employment_db;

-- USERS: central auth table with roles
CREATE TABLE IF NOT EXISTS users (
  user_id INT AUTO_INCREMENT PRIMARY KEY,
  email VARCHAR(190) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('worker','employer','admin') NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- EMPLOYERS (FK to users)
CREATE TABLE IF NOT EXISTS employers (
  employer_id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL UNIQUE,
  company_name VARCHAR(150) NOT NULL,
  location VARCHAR(120),
  phone VARCHAR(20),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_employer_user
    FOREIGN KEY (user_id) REFERENCES users(user_id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- WORKERS (HASH-partitioned) — no FK to users due to partitioning constraints
-- Replaced FULLTEXT with normal INDEX
CREATE TABLE IF NOT EXISTS workers (
  worker_id INT NOT NULL AUTO_INCREMENT,
  user_id INT NOT NULL,
  full_name VARCHAR(150) NOT NULL,
  age INT,
  gender ENUM('male','female','other'),
  location VARCHAR(120),
  phone VARCHAR(20),
  skills TEXT NOT NULL,
  experience_years TINYINT UNSIGNED DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (worker_id),
  UNIQUE KEY uq_worker_user (user_id,worker_id),
  INDEX idx_worker_skills (skills(255))
) ENGINE=InnoDB
PARTITION BY HASH(worker_id)
PARTITIONS 8;

-- JOBS (RANGE-partitioned by year of posted_at) — no FK to employers due to partitioning constraints
-- Replaced FULLTEXT with normal INDEX
CREATE TABLE IF NOT EXISTS jobs (
  job_id INT NOT NULL AUTO_INCREMENT,
  employer_id INT NOT NULL,
  title VARCHAR(150) NOT NULL,
  required_skills TEXT NOT NULL,
  description TEXT,
  salary_min DECIMAL(10,2) DEFAULT NULL,
  salary_max DECIMAL(10,2) DEFAULT NULL,
  location VARCHAR(120),
  status ENUM('open','closed') NOT NULL DEFAULT 'open',
  posted_at DATE NOT NULL,
  PRIMARY KEY (job_id, posted_at),
  KEY idx_jobs_employer (employer_id),
  INDEX idx_job_required_skills (required_skills(255))
) ENGINE=InnoDB
PARTITION BY RANGE (YEAR(posted_at)) (
  PARTITION p2023 VALUES LESS THAN (2024),
  PARTITION p2024 VALUES LESS THAN (2025),
  PARTITION p2025 VALUES LESS THAN (2026),
  PARTITION pmax  VALUES LESS THAN MAXVALUE
);

-- APPLICATIONS (keep normal FKs here to simplify)
CREATE TABLE IF NOT EXISTS applications (
  application_id INT AUTO_INCREMENT PRIMARY KEY,
  job_id INT NOT NULL,
  worker_id INT NOT NULL,
  application_status ENUM('pending','approved','rejected') DEFAULT 'pending',
  applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  KEY idx_app_job (job_id),
  KEY idx_app_worker (worker_id)
) ENGINE=InnoDB;

-- ADMIN PROFILE
CREATE TABLE IF NOT EXISTS admins (
  admin_id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL UNIQUE,
  admin_name VARCHAR(150) NOT NULL,
  department VARCHAR(120),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_admin_user
    FOREIGN KEY (user_id) REFERENCES users(user_id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- ADMIN ACTIVITY LOG (optional)
CREATE TABLE IF NOT EXISTS admin_actions (
  action_id INT AUTO_INCREMENT PRIMARY KEY,
  admin_user_id INT NOT NULL,
  action_type VARCHAR(80),
  target_table VARCHAR(80),
  target_id INT,
  note VARCHAR(255),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (admin_user_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Views (simple; app can also use direct SQL)
CREATE OR REPLACE VIEW open_positions_view AS
SELECT job_id, title, location, posted_at, status
FROM jobs
WHERE status='open';
