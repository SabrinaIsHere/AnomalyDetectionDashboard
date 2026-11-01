# Projet needs authentication to prevent attackers from seeing how what they do affects the alert system and passively mapping the network

import functools
from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from anomaly_detector.db import get_db


bp = Blueprint('auth', __name__, url_prefix='/auth')


# TODO: Users should be a little more locked down than this
@bp.route('/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        error = None

        if not username:
            error = 'No username provided'
        elif not password:
            error = 'No password provided'

        if error is None:
            username = username.strip()
            password = password.strip()
            try:
                cur = db.cursor()
                cur.execute(
                    "INSERT INTO users (username, password) VALUES (?, ?)",
                    (username, generate_password_hash(password))
                )
                db.commit()
                cur.close()
            except db.IntegrityError:
                error = f"User {username} is already registered"
            else:
                return redirect(url_for("auth.login"))

        flash(error)

    return render_template('auth/register.html')

@bp.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        # Don't want user failing on an accidental space
        if username is not None: 
            username = username.strip()
        if password is not None: 
            password = password.strip()
        db = get_db()
        error = None
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cur.fetchone()
        cur.close()

        print(user)
        if user is None or not check_password_hash(user['password'], password):
            # Obfuscate if user or password was incorrect to prevent user enumeration
            error = "Incorrect username or password"

        if error is None:
            session.clear()
            session['user_id'] = user['id']
            return redirect(url_for('index'))

        flash(error)

    return render_template('auth/login.html')


@bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


@bp.before_app_request
def load_logged_in_user():
    user_id = session.get('user_id')

    if user_id is None:
        g.user = None
    else:
        cur = get_db().cursor()
        cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        g.user = cur.fetchone()
        cur.close()


# Require user to be logged in to access the view
def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for('auth.login'))
        return view(**kwargs)
    return wrapped_view

# Require user to be admin
def admin_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if not g.user or not g.user.admin:
            return redirect(url_for('auth.login'))
        return view(**kwargs)
    return wrapped_view
