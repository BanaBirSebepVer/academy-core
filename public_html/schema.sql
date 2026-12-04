-- ==============================================================================
-- Academy Community Hub - Database Schema & Migration
-- ==============================================================================
-- Database: canbekcan_academy (or your panel DB name)
-- Charset: utf8mb4 / Collation: utf8mb4_unicode_ci
-- ==============================================================================

-- 1. Sites Directory Table
CREATE TABLE IF NOT EXISTS academy_sites (
    id INT AUTO_INCREMENT PRIMARY KEY,
    hostname VARCHAR(255) NOT NULL,
    site_url VARCHAR(500) NOT NULL,
    author VARCHAR(255) NULL,
    title VARCHAR(255) NULL,
    email VARCHAR(255) NULL,
    institution VARCHAR(255) NULL,
    faculty VARCHAR(255) NULL,
    department VARCHAR(255) NULL,
    avatar VARCHAR(500) NULL,
    country VARCHAR(100) NULL,
    fields VARCHAR(255) NULL,
    keywords TEXT NULL,
    repository VARCHAR(255) NULL,
    bio_tr TEXT NULL,
    bio_en TEXT NULL,
    social_profiles JSON NULL,
    build_id VARCHAR(100) NULL,
    registered_at DATETIME NOT NULL,
    last_ping_at DATETIME NOT NULL,
    updated_at DATETIME NULL,
    is_verified TINYINT(1) NOT NULL DEFAULT 1,
    INDEX idx_site_url (site_url(191)),
    INDEX idx_hostname (hostname),
    INDEX idx_verified_updated (is_verified, updated_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Anonymous Pageviews Table
CREATE TABLE IF NOT EXISTS academy_pageviews (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    site_id INT NULL,
    hostname VARCHAR(255) NOT NULL,
    path VARCHAR(500) NOT NULL,
    title VARCHAR(255) NULL,
    referrer VARCHAR(500) NULL,
    viewed_at DATETIME NOT NULL,
    INDEX idx_site_time (hostname, viewed_at),
    INDEX idx_viewed_at (viewed_at),
    INDEX idx_path (path(191)),
    CONSTRAINT fk_site FOREIGN KEY (site_id) REFERENCES academy_sites(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ==============================================================================
-- Migration Commands for Existing Databases (Safe to run in phpMyAdmin)
-- ==============================================================================
ALTER TABLE academy_sites
    ADD COLUMN IF NOT EXISTS faculty VARCHAR(255) NULL AFTER department,
    ADD COLUMN IF NOT EXISTS avatar VARCHAR(500) NULL AFTER faculty,
    ADD COLUMN IF NOT EXISTS country VARCHAR(100) NULL AFTER avatar,
    ADD COLUMN IF NOT EXISTS fields VARCHAR(255) NULL AFTER country,
    ADD COLUMN IF NOT EXISTS keywords TEXT NULL AFTER fields,
    ADD COLUMN IF NOT EXISTS build_id VARCHAR(100) NULL AFTER social_profiles,
    ADD COLUMN IF NOT EXISTS updated_at DATETIME NULL AFTER last_ping_at,
    ADD COLUMN IF NOT EXISTS is_verified TINYINT(1) NOT NULL DEFAULT 1 AFTER updated_at;
