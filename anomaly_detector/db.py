import click
import mariadb
import mariadb.constants.CLIENT as CLIENT
from datetime import datetime
from flask import current_app, g
from werkzeug.security import generate_password_hash

schema = '''
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS traffic;

-- Needed for authentication, to prevent passive network discovery by attackers
CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTO_INCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                admin BOOLEAN NOT NULL
);

--INSERT INTO users VALUES(1, "admin", "admin", true);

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
'''

def get_db():
    if 'db' not in g:
        g.db = mariadb.connect(
            **current_app.config['DATABASE'],
            client_flag=CLIENT.MULTI_STATEMENTS
            #detect_types=sqlite3.PARSE_DECLTYPES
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
    cur.execute(schema)
    cur.execute('INSERT INTO users (username, password, admin) VALUES("admin", ?, true);', [generate_password_hash('admin')])
    cur.close()
    db.commit()

@click.command('init-db')
def init_db_command():
    # Clear existing data and create tables
    init_db()
    click.echo('Initialized the database')

#sqlite3.register_converter(
#    "timestamp", lambda v: datetime.fromisoformat(v.decode())
#)

def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
