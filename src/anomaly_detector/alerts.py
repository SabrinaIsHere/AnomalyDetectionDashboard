# Alerts are generated every 30 seconds when they're checked for, and are then displayed to the user with a live updating
# web page
# Upon generation, alerts are stored in the database until they're cleared by the user

import mariadb
from datetime import datetime, timedelta
from math import sqrt
from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from anomaly_detector.db import get_db
from anomaly_detector.auth import login_required
from collections import defaultdict


bp = Blueprint('alerts', __name__, url_prefix='/alerts')
# Not exactly best practive but it works
db = None
DB_ARGS = ""
# This is not the ideal way to do this but I'm sick of wrangling sql
# Outside of device context; ['device']['minute']
device_minutes = defaultdict(lambda: defaultdict(int))
last_minute_cached = None
DATETIME_FMT = "%Y-%m-%d %H:%M"
# Minimum packets per minute to alert on
# TODO: Configure via website
alert_threshold = 100


# Evil function
def populate_device_minutes():
    # TODO: Cut off seconds from timestamp
    global db
    assert db != None
    cur = db.cursor(dictionary=True)
    for device in get_devices():
        cur.execute("SELECT * FROM packets WHERE src = ?", (device,))
        for row in cur.fetchall():
            # Remove trailing seconds
            device_minutes[device][row['timestamp'].strftime(DATETIME_FMT)] += 1
    cur.close()

def init(app):
    global db
    global DB_ARGS
    DB_ARGS = app.config['DATABASE']
    db = mariadb.connect(**DB_ARGS)
    populate_device_minutes()

# TODO: Live update alerts
@bp.route('/', methods=('GET', 'POST'))
@login_required
def index():
    cur = g.db.cursor()
    if request.method == 'POST':
        error = None
        action = None
        if request.form.get('clear_all'):
            action = "clear all"
        elif request.form.get('clear_alert'):
            action = "clear alert"
        else:
            error = "Invalid form"

        alert_id = request.form.get('alert_id')
        if action == "clear alert" and not alert_id:
            error = "Invalid form"

        if not error:
            if action == "clear all":
                cur.execute("DELETE FROM alerts")
            elif action == "clear alert":
                cur.execute("DELETE FROM alerts WHERE id = ?", (alert_id,))
            g.db.commit()
        else: flash(error)

    cur.close()
    return render_template('alerts/index.html', alerts=get_alerts())

def new_alert(device, time, reason):
    global db
    assert db != None
    cur = db.cursor()
    cur.execute(
            "SELECT * FROM alerts WHERE device = ?",
            (device,)
    )
    if len(cur.fetchall()) > 0:
        cur.close()
        return
    try:
        cur.execute(
                "INSERT INTO alerts (device, timestamp, reason) VALUES((?), (?), (?))", 
                (device, time, reason)
        )
        db.commit()
    except:
        # Might error out if duplicate device is added, ignore that
        pass
    cur.close()

def get_alerts():
    cur = g.db.cursor(dictionary=True)
    cur.execute("SELECT * FROM alerts")
    alerts = cur.fetchall()
    cur.close()
    return alerts

def get_devices():
    global db
    assert db != None
    cur = db.cursor()
    cur.execute("SELECT DISTINCT src FROM packets")
    src_ips = [ip[0] for ip in cur.fetchall()]
    cur.close()
    return src_ips

# Integrates data from new minute
# Doesn't safety check that it's not recording a minute twice
def cache_minute():
    global db
    assert db != None
    cur = db.cursor()
    for device in get_devices():
        cur.execute(
                "SELECT COUNT(*) FROM packets WHERE timestamp >= DATE_SUB(CURRENT_TIMESTAMP, INTERVAL 1 MINUTE) AND src = ?",
                (device,)
        )
        last_minute = cur.fetchone()[0]
        device_minutes[device][datetime.now().strftime(DATETIME_FMT)] = last_minute
    cur.close()

# Returns avg and stddev traffic volume over a minute of passed device
# Outside flask application context
def get_device_stats(device):
    global db
    assert db != None
    # TODO: More elegant way to do this
    stddev = 0
    # Setup variables
    cur = db.cursor()
    times = device_minutes[device]
    if len(list(times)) == 0:
        return -1, -1
    first_time = datetime.strptime(list(times)[0], DATETIME_FMT)
    minute_count = int((datetime.now() - first_time).total_seconds() // 60) + 1
    # Get average first bc it's needed for stddev
    cur.execute(
            "SELECT COUNT(*) FROM packets WHERE src = ?",
            (device,)
    )
    avg = cur.fetchone()[0] / minute_count
    # Get stddev
    for minute in (first_time + timedelta(n) for n in range(minute_count)):
        stddev += (times[minute.strftime(DATETIME_FMT)] - avg) ** 2
    stddev = sqrt(stddev / minute_count)
    cur.close()
    return (avg, stddev,)

# Periodically run by the scheduler, notably outside application context for flask
def check_for_alerts():
    global db
    global DB_ARGS
    db = mariadb.connect(**DB_ARGS)
    assert db != None
    cur = db.cursor()
    for device in get_devices():
        avg, stddev = get_device_stats(device)
        if avg == -1 or stddev == -1:
            continue
        calculated_threshold = int(avg + (stddev * 3))
        if calculated_threshold < alert_threshold:
            continue
        # Get amount from last minute
        cur.execute(
                "SELECT COUNT(*) FROM packets WHERE timestamp >= DATE_SUB(CURRENT_TIMESTAMP, INTERVAL 1 MINUTE) AND src = ?",
                (device,)
        )
        last_minute = cur.fetchone()[0]
        # If amount from last minute is above 2 stddevs of average, trigger an alert
        if last_minute >= calculated_threshold and int(avg) > 1:
            cur.execute(
                    "SELECT COUNT(*) FROM alerts WHERE device = ?",
                    (device,)
            )
            if cur.fetchone()[0] == 0:
                new_alert(device, datetime.now(), f"Device traffic ({last_minute} packets) is above statistical threshold ({calculated_threshold} per minute)")
 
    # I could rely on only checking once a minute but that feels brittle and annoying while testing
    if last_minute_cached == None or last_minute_cached != datetime.now().strftime(DATETIME_FMT):
        cache_minute()
    cur.close()
