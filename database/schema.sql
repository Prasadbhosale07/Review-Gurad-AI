-- ============================================================
--  Fake Review Detection System — Database Schema
--  Database: fake_review_system
-- ============================================================

CREATE DATABASE IF NOT EXISTS fake_review_system
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE fake_review_system;

-- ── Users table ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id            INT          NOT NULL AUTO_INCREMENT,
    username      VARCHAR(80)  NOT NULL UNIQUE,
    password_hash VARCHAR(256) NOT NULL,
    created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id)
) ENGINE=InnoDB;

-- ── Reviews table ────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS reviews (
    id          INT           NOT NULL AUTO_INCREMENT,
    review_text TEXT          NOT NULL,
    prediction  VARCHAR(10)   NOT NULL COMMENT 'Fake or Genuine',
    confidence  FLOAT         NOT NULL,
    user_id     INT           NOT NULL,
    created_at  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_created (user_id, created_at)
) ENGINE=InnoDB;

-- ── Optional: seed a demo user (password = "demo1234") ───────
-- INSERT INTO users (username, password_hash)
-- VALUES ('demo', 'pbkdf2:sha256:...');   -- generate via Python
