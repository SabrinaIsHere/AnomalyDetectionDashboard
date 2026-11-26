from flask import Blueprint, flash, g, redirect, render_template, request, jsonify, url_for, session
from werkzeug.exceptions import abort
from anomaly_detector.auth import login_required
from anomaly_detector.db import get_db
from werkzeug.security import check_password_hash, generate_password_hash

bp = Blueprint('settings', __name__, url_prefix='/settings')

@bp.route('/preferences', methods=('GET', 'POSt'))
@login_required
def preferences():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],))
    user = cur.fetchone()
    if request.method == 'POST':
        username = request.form['username']
        new_password = request.form.get('new_password')
        current_password = request.form['current_password']
        dark = request.form.get('dark') != None
        error = None

        if not username:
            error = 'No username provided'
        elif not current_password:
            error = 'Current password must be provided'
        elif not check_password_hash(user['password'], current_password):
            error = 'Incorrent password'

        if error is None:
            username = username.strip()
            current_password = current_password.strip()

            try:
                if new_password:
                    new_password = new_password.strip()
                    cur.execute(
                        "UPDATE users SET password = ? WHERE id = ?",
                        (generate_password_hash(new_password), user['id'])
                    )
                if username != user['username']:
                    cur.execute(
                        "UPDATE users SET username = ? WHERE id = ?",
                        (username, user['id'])
                    )
                if dark != user['dark']:
                    cur.execute(
                        "UPDATE users SET dark = ? WHERE id = ?",
                        (dark, user['id'])
                    )
                db.commit()
                cur.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],))
                user = cur.fetchone()
            except db.IntegrityError:
                error = f"Unable to update settings of {user['username']} (new username is likely taken)"
            #else:
            #    return redirect(url_for("auth.login"))

        if error: flash(error)

    print(user)
    cur.close()
    return render_template('settings/preferences.html', username=user['username'], dark=(user['dark'] == 1))

@bp.route('/users', methods=('GET', 'POST'))
@login_required
def user():
    return render_template('settings/users.html')

