# Main part of the front end, defining index and all the stuff that displays network data to the user

from flask import Blueprint, flash, g, redirect, render_template, request, url_for
from werkzeug.exceptions import abort
from anomaly_detector.auth import login_required
from anomaly_detector.db import get_db
from bokeh.plotting import figure
from bokeh.embed import components
from bokeh.models import ColumnDataSource

bp = Blueprint('data', __name__)

@bp.route('/')
@login_required
def index():
    # TODO: Fetching and displaying traffic data

    cur = g.db.cursor(dictionary=True)
    #cur.execute("SELECT * FROM packets")
    #packets = cur.fetchall()
    cur.execute("SELECT timestamp, COUNT(*) AS num FROM packets GROUP BY timestamp ORDER BY count DESC")
    packet_volumes = cur.fetchall()
    cur.close()
    #print(packet_volumes)
    # Get all recorded seconds
    # NOTE: What a mess
    # TODO: This is too inefficient

    #dates = {}
    #for packet in packets:
    #    if not packet['timestamp'] in dates:
    #        dates[packet['timestamp']] = 1
    #    else:
    #        dates[packet['timestamp']] += 1
    source = ColumnDataSource(data=dict(date=packet_volumes.keys(), number=packet_volumes.values()))
    p = figure(title="Volume graph", height=350, sizing_mode="stretch_width", x_axis_type="datetime")
    p.line('date', 'number', source=source)
    script, div = components(p)
    return render_template('data/index.html', script=script, div=div)
    #return render_template('data/index.html')
