# Alerts are generated every 30 seconds when they're checked for, and are then displayed to the user with a live updating
# web page
# Upon generation, alerts are stored in the database until they're cleared by the user

from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from anomaly_detector.db import get_db
from anomaly_detector.auth import login_required


bp = Blueprint('alerts', __name__, url_prefix='/alerts')


# TODO: Live update alerts
@bp.route('/', methods=('GET', 'POST'))
@login_required
def index():
    if request.method == 'POST':
        pass
    return render_template('alerts/index.html', alerts=get_alerts())

def new_alert(device, time, reason):
    db = get_db()
    cur = db.cursor()
    cur.execute(
            "INSERT INTO alerts (device, timestamp, reason) VALUES((?), (?), (?))", 
            (device, time, reason)
    )
    db.comit()
    cur.close()

def get_alerts():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM alerts")
    alerts = cur.fetchall()
    return alerts

# Periodically run by the scheduler
def check_for_alerts():
    pass
