DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS traffic;

-- Needed for authentication, to prevent passive network discovery by attackers
CREATE TABLE users (
		id INTEGER PRIMARY KEY AUTO_INCREMENT,
		username TEXT UNIQUE NOT NULL,
		password TEXT NOT NULL,
		admin BOOLEAN NOT NULL
);

INSERT INTO users VALUES(1, "admin", "admin", true);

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

