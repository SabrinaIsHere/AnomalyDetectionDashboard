# Main part of the front end, defining index and all the stuff that displays network data to the user
# This helped a lot: https://davidhamann.de/2018/02/11/integrate-bokeh-plots-in-flask-ajax/

from flask import Blueprint, flash, g, redirect, render_template, request, jsonify, url_for
from werkzeug.exceptions import abort
from anomaly_detector.auth import login_required
from anomaly_detector.db import get_db
from bokeh.plotting import figure
from bokeh.embed import components
from bokeh.models import ColumnDataSource
from bokeh.models.sources import AjaxDataSource

bp = Blueprint('data', __name__)

@bp.route('/')
@login_required
def index():
    # TODO: Graphs other than volume
    plots = []
    plots.append(make_volume_plot())
    return render_template('data/index.html', plots=plots)

def make_volume_plot():
    cur = g.db.cursor()
    # Get amount of packets by second
    cur.execute("SELECT timestamp, COUNT(*) FROM packets GROUP BY timestamp")
    packet_volumes = cur.fetchall()
    cur.close()
    # Process into format bokeh likes
    times, amounts = zip(*packet_volumes)
    #source = ColumnDataSource(data=dict(date=times, number=amounts))
    # TODO: Make this work with append somehow
    source = AjaxDataSource(data_url=url_for("data.volume"), polling_interval=2000, mode='replace')
    #source = AjaxDataSource(data_url=request.url_root + 'volume/', polling_interval=2000, mode='replace')
    source.data = dict(date=times, number=amounts)
    # Define figure
    p = figure(title="Volume graph", height=350, sizing_mode="stretch_width", x_axis_type="datetime")
    p.line('date', 'number', source=source)
    #script, div = components(p)
    # Return template shown to user
    return components(p)

@bp.route('/volume', methods=['POST'])
def volume():
    cur = g.db.cursor()
    cur.execute("SELECT timestamp, COUNT(*) FROM packets GROUP BY timestamp")
    packet_volumes = cur.fetchall()
    cur.close()
    times_bad_format, amounts = zip(*packet_volumes)
    times = []
    # TODO: Make this prettier
    # TODO: Format is displaying wrong, sorting in ms buckets alongside seconds or whatever
    for time in times_bad_format:
        # Bokeh apparently requires timestamp format for this
        times.append(time.timestamp())
    return jsonify(date=times, number=amounts)
