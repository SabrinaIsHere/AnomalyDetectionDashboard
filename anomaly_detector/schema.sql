DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS traffic;

-- Needed for authentication, to prevent passive network discovery by attackers
CREATE TABLE users (
		id INTEGER PRIMARY KEY AUTOINCREMENT,
		username TEXT UNIQUE NOT NULL,
		password TEXT NOT NULL
);

-- This is mostly a placeholder, it'll undergo significant revision when I've got the network sniffing up
CREATE TABLE traffic (
		id INTEGER PRIMARY KEY AUTOINCREMENT,
		value TEXT NOT NULL
);
