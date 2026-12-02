# I would really have preferred to use sqlite, but it doesn't do concurrency well enough to handle this use case
# TODO: Move init-db to setup script

import click
import mariadb
import mariadb.constants.CLIENT as CLIENT
from flask import current_app, g
from werkzeug.security import generate_password_hash

# My concession to weird file issues with schema.sql
schema = '''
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
                device TEXT NOT NULL,
                timestamp DATETIME NOT NULL,
                reason TEXT NOT NULL
);
'''

def get_db():
    if 'db' not in g:
        g.db = mariadb.connect(
            **current_app.config['DATABASE'],
            client_flag=CLIENT.MULTI_STATEMENTS
        )

    return g.db

def close_db(e=None):
    db = g.pop('db', None)
    
    if db is not None:
        db.close()

def init_db():
    global schema
    db = get_db()

    cur = db.cursor()
    #cur.execute(schema)
    cur.execute('INSERT INTO users (username, password, admin) VALUES("admin", ?, true);', [generate_password_hash('admin')])
    cur.close()
    db.commit()

@click.command('init-db')
def init_db_command():
    # Clear existing data and create tables
    init_db()
    click.echo('Initialized the database')

def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
