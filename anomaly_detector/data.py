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
    # TODO: Graphs other than volume

    cur = g.db.cursor()
    # Get amount of packets by second
    cur.execute("SELECT timestamp, COUNT(*) FROM packets GROUP BY timestamp")
    packet_volumes = cur.fetchall()
    cur.close()
    # Process into format bokeh likes
    times, amounts = zip(*packet_volumes)
    source = ColumnDataSource(data=dict(date=times, number=amounts))
    # Define figure
    p = figure(title="Volume graph", height=350, sizing_mode="stretch_width", x_axis_type="datetime")
    p.line('date', 'number', source=source)
    script, div = components(p)
    # Return template shown to user
    return render_template('data/index.html', script=script, div=div)
