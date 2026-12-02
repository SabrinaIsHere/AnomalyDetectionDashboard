# Main part of the front end, defining index and all the stuff that displays network data to the user
# This helped a lot: https://davidhamann.de/2018/02/11/integrate-bokeh-plots-in-flask-ajax/
# TODO: Separate data stuff with prefix from dashboard maybe?
# TODO: Configurable display of data from last x minutes

from datetime import datetime
from flask import Blueprint, flash, g, redirect, render_template, request, jsonify, url_for
from werkzeug.exceptions import abort
from anomaly_detector.auth import login_required
from anomaly_detector.db import get_db
from bokeh.plotting import figure
from bokeh.embed import components
from bokeh.models.sources import AjaxDataSource
from bokeh.themes import built_in_themes

bp = Blueprint('data', __name__)

# Helper function to get the current bokeh theme
def get_bokeh_theme():
    return built_in_themes['dark_minimal' if g.user['dark'] == 1 else 'caliber']

@bp.route('/', methods=['GET', 'POST'])
@login_required
def index():
    if request.method == 'POST':
        if request.form.get('clear_db') != None and g.user['admin'] == 1:
            try:
                db = get_db()
                cur = db.cursor()
                cur.execute("DELETE FROM packets;")
                db.commit()
                cur.close()
            except:
                flash("Internal database error. Please try again")
        else:
            flash("Non-admins cannot clear the database")
    # TODO: Graphs other than volume
    plots = []
    plots.append(make_volume_plot())
    plots.append(make_protocol_plot("tcp"))
    plots.append(make_protocol_plot("udp"))
    return render_template('data/index.html', plots=plots, devices=get_devices())

def make_volume_plot():
    # TODO: Make this work with append somehow
    source = AjaxDataSource(data_url=url_for("data.volume"), polling_interval=2000, mode='replace')
    source.data = dict(date=[], number=[])
    # Define figure
    p = figure(title="Volume Graph", height=350, sizing_mode="stretch_width", x_axis_type="datetime")
    p.line('date', 'number', source=source)
    # Return template shown to user
    return components(p, theme=get_bokeh_theme())

# Protocol can be 'tcp' or 'udp'
# Single function to combine udp and tcp plot logic
def make_protocol_plot(protocol):
    # TODO: Make this work with append somehow
    source = AjaxDataSource(data_url=url_for(f"data.{protocol}"), polling_interval=2000, mode='replace')
    source.data = dict(date=[], number=[])
    # Define figure
    p = figure(title=f"{protocol.upper()} Graph", height=350, sizing_mode="stretch_width", x_axis_type="datetime")
    p.line('date', 'number', source=source)
    # Return template shown to user
    return components(p, theme=get_bokeh_theme())

# Thanks https://github.com/hhprogram/PyramidSite/blob/master/webgraphing/views/ajaxView.py#L36
def unix_time_from_epoch(dt: datetime, milli=True):
    """helper function that takes a datetime object and then returns the milli-seconds from epoch by default
    if milli is false then returns the seconds from epoch"""
    scalar = 1
    if milli:
        scalar = 1000
    return (dt - datetime.utcfromtimestamp(0)).total_seconds()*scalar

@bp.route('/volume', methods=['POST'])
def volume():
    cur = g.db.cursor()
    cur.execute("SELECT timestamp, COUNT(*) FROM packets GROUP BY timestamp")
    packet_volumes = cur.fetchall()
    cur.close()
    # In case the db was just cleared
    if len(packet_volumes) == 0:
        return jsonify(date=[], number=[])
    times_bad_format, amounts = zip(*packet_volumes)
    times = []
    for time in times_bad_format:
        # Bokeh is weird about timedate formats
        times.append(unix_time_from_epoch(time))
    return jsonify(date=times, number=amounts)

@bp.route('/tcp', methods=['POST'])
def tcp():
    cur = g.db.cursor()
    cur.execute("SELECT timestamp, COUNT(*) FROM packets WHERE type='TCP' GROUP BY timestamp")
    packet_volumes = cur.fetchall()
    cur.close()
    # In case the db was just cleared
    if len(packet_volumes) == 0:
        return jsonify(date=[], number=[])
    times_bad_format, amounts = zip(*packet_volumes)
    times = []
    for time in times_bad_format:
        # Bokeh is weird about timedate formats
        times.append(unix_time_from_epoch(time))
    return jsonify(date=times, number=amounts)

@bp.route('/udp', methods=['POST'])
def udp():
    cur = g.db.cursor()
    cur.execute("SELECT timestamp, COUNT(*) FROM packets WHERE type='UDP' GROUP BY timestamp")
    packet_volumes = cur.fetchall()
    cur.close()
    # In case the db was just cleared
    if len(packet_volumes) == 0:
        return jsonify(date=[], number=[])
    times_bad_format, amounts = zip(*packet_volumes)
    times = []
    for time in times_bad_format:
        # Bokeh is weird about timedate formats
        times.append(unix_time_from_epoch(time))
    return jsonify(date=times, number=amounts)

# I don't think this needs to be live updating, might reevaluate, might add a refresh button
# Just gets a list of all known IP addresses
def get_devices():
    cur = g.db.cursor()
    #cur.execute("SELECT src, COUNT(*) FROM packets GROUP BY src")
    cur.execute("SELECT DISTINCT src FROM packets")
    src_ips = [ip[0] for ip in cur.fetchall()]
    cur.close()
    return src_ips
