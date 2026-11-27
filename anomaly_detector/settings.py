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
    # TODO: g.user?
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

    cur.close()
    return render_template('settings/preferences.html', username=user['username'], dark=(user['dark'] == 1))

@bp.route('/users', methods=('GET', 'POST'))
@login_required
def users():
    # Just in case
    # TODO: Require password for this
    if g.user['admin'] != 1: return redirect(url_for('data.index'))
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        print(request.form)
        username = request.form['username']
        password = request.form.get('password')
        error = None
        
        action = None
        if request.form.get('new_user'):
            action = "new"
        elif request.form.get('modify_user'):
            action = "modify"
        elif request.form.get('delete_user'):
            action = "delete"
        else:
            error = "Invalid form"

        if not username:
            error = 'No username provided'
        elif action == "new" and not password:
            error = 'No password provided'
        elif action != "new" and not request.form.get('user_id'):
            # This shouldn't normally happen so attackers shouldn't get specific error messages
            error = 'Invalid Form'

        if error is None:
            username = username.strip()

            try:
                if action == "new":
                    assert password != None
                    password = password.strip()
                    cur.execute(
                        "INSERT INTO users (username, password) VALUES (?, ?)",
                        (username, generate_password_hash(password))
                    )
                elif action == "modify":
                    user_id = int(request.form['user_id'])
                    admin = request.form.get('admin') != None
                    if username != g.user['username']:
                        cur.execute(
                            "UPDATE users SET username = ? WHERE id = ?",
                            (username, user_id)
                        )
                    if password:
                        assert password != None and password != ""
                        password = password.strip()
                        cur.execute(
                            "UPDATE users SET password = ? WHERE id = ?",
                            (generate_password_hash(password), user_id)
                        )
                    # admin must be an admin
                    print(f"{user_id}: {admin}")
                    if user_id == 1 and not admin:
                        error = "Admin must maintain admin privileges"
                    else:
                        cur.execute(
                            "UPDATE users SET admin = ? WHERE id = ?",
                            (admin, user_id)
                        )
                elif action == "delete":
                    user_id = int(request.form['user_id'])
                    if user_id == 1:
                        error = "Admin cannot be deleted"
                    else:
                        cur.execute(
                            "DELETE FROM users WHERE id = ?",
                            (user_id,)
                        )
                if not error: db.commit()
            except db.IntegrityError:
                if action == "new":
                    error = f"Unable to create user '{username}' (Username is likely taken)"
                else:
                    error = f"Unable to update settings of '{username}'"
            #else:
            #    return redirect(url_for("auth.login"))

        if error: flash(error)

    cur.execute("SELECT * FROM users", ())
    users = cur.fetchall()
    cur.close()
    return render_template('settings/users.html', users=users)

