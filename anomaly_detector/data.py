# Main part of the front end, defining index and all the stuff that displays network data to the user

from flask import Blueprint, flash, g, redirect, render_template, request, url_for
from werkzeug.exceptions import abort
from anomaly_detector.auth import login_required
from anomaly_detector.db import get_db

bp = Blueprint('data', __name__)

@bp.route('/')
@login_required
def index():
    # TODO: Fetching and displaying traffic data
    return render_template('data/index.html')

# Called every second to generate charts to display on dashboard
def gen_charts():
    print("gen charts called")
