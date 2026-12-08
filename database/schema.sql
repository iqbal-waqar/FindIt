-- FindIt database schema (MySQL 8). Run with:  python database/setup_db.py

CREATE TABLE IF NOT EXISTS users (
    uid         VARCHAR(128) PRIMARY KEY,           -- Firebase user id
    name        VARCHAR(120) NOT NULL,
    email       VARCHAR(190) NOT NULL UNIQUE,
    photo_url   VARCHAR(500),
    phone       VARCHAR(30),
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_login  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS items (
    item_id         INT AUTO_INCREMENT PRIMARY KEY,
    finder_uid      VARCHAR(128) NOT NULL,
    title           VARCHAR(120) NOT NULL,
    description     TEXT,
    category        VARCHAR(60) NOT NULL,
    location_found  VARCHAR(80) NOT NULL,
    location_detail VARCHAR(160),
    date_found      DATE NOT NULL,
    contact_info    VARCHAR(190) NOT NULL,
    image_key       VARCHAR(300),                   -- S3 object key
    status          ENUM('available','claimed','returned') NOT NULL DEFAULT 'available',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_items_user FOREIGN KEY (finder_uid) REFERENCES users(uid) ON DELETE CASCADE,
    INDEX idx_items_created (created_at),
    INDEX idx_items_finder (finder_uid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS claims (
    claim_id      INT AUTO_INCREMENT PRIMARY KEY,
    item_id       INT NOT NULL,
    claimer_uid   VARCHAR(128) NOT NULL,
    proof_message TEXT NOT NULL,
    status        ENUM('pending','accepted','rejected') NOT NULL DEFAULT 'pending',
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at   DATETIME NULL,
    CONSTRAINT fk_claims_item FOREIGN KEY (item_id) REFERENCES items(item_id) ON DELETE CASCADE,
    CONSTRAINT fk_claims_user FOREIGN KEY (claimer_uid) REFERENCES users(uid) ON DELETE CASCADE,
    UNIQUE KEY uq_claim_once (item_id, claimer_uid),
    INDEX idx_claims_item_status (item_id, status, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS item_history (
    history_id  INT AUTO_INCREMENT PRIMARY KEY,
    item_id     INT NOT NULL,
    event_type  VARCHAR(40) NOT NULL,
    message     VARCHAR(300) NOT NULL,
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_history_item FOREIGN KEY (item_id) REFERENCES items(item_id) ON DELETE CASCADE,
    INDEX idx_history_item (item_id, history_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS lost_alerts (
    alert_id      INT AUTO_INCREMENT PRIMARY KEY,
    user_uid      VARCHAR(128) NOT NULL,
    title         VARCHAR(120) NOT NULL,
    description   TEXT,
    category      VARCHAR(60) NOT NULL,
    location_lost VARCHAR(80),
    status        ENUM('active','closed') NOT NULL DEFAULT 'active',
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_alerts_user FOREIGN KEY (user_uid) REFERENCES users(uid) ON DELETE CASCADE,
    INDEX idx_alerts_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS matches (
    match_id   INT AUTO_INCREMENT PRIMARY KEY,
    alert_id   INT NOT NULL,
    item_id    INT NOT NULL,
    score      INT NOT NULL,
    seen       TINYINT(1) NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_matches_alert FOREIGN KEY (alert_id) REFERENCES lost_alerts(alert_id) ON DELETE CASCADE,
    CONSTRAINT fk_matches_item FOREIGN KEY (item_id) REFERENCES items(item_id) ON DELETE CASCADE,
    UNIQUE KEY uq_match (alert_id, item_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
