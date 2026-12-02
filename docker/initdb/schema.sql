USE anomaly_detector;

DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS traffic;
DROP TABLE IF EXISTS alerts;

-- Needed for authentication, to prevent passive network discovery by attackers
CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTO_INCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                admin BOOLEAN DEFAULT false NOT NULL,
                dark BOOLEAN DEFAULT false NOT NULL
);

--INSERT INTO users VALUES(1, "admin", "admin", true, false);

-- Stores scraped traffic
CREATE TABLE packets (
                id INTEGER PRIMARY KEY AUTO_INCREMENT,
                interface TEXT,
                type TEXT,
                protocol TEXT,
                src TEXT,
                dst TEXT,
                sport INTEGER,
                dport INTEGER,
                length INTEGER,
                timestamp DATETIME
);

--- Buffer alerts
CREATE TABLE alerts (
                id INTEGER PRIMARY KEY AUTO_INCREMENT,
                device TEXT UNIQUE NOT NULL,
                timestamp DATETIME NOT NULL,
                reason TEXT NOT NULL
);
