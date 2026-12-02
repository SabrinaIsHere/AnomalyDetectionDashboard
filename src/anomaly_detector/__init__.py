import os
from flask import Flask
from apscheduler.schedulers.background import BackgroundScheduler

def create_app(test_config=None):
    # Create and configure app
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY='dev',
        # TODO: Not production ready
        DATABASE={
            'user' : "ad",
            'password' : "ad",
            'host' : "db", # Should be the dns provided url for the mariadb container
            #'host': "127.0.0.1",
            'port' : 3306,
            'database' : "anomaly_detector"
        }
    )

    if test_config is None:
        # Load instance config if it exists, when not testing
        app.config.from_pyfile('config.py', silent=True)
    else:
        # Load test config
        app.config.from_mapping(test_config)

    # Ensure instance folder exists
    os.makedirs(app.instance_path, exist_ok=True)

    # Call all the init stuff and register endpoints
    from . import db, auth, data, settings, alerts
    db.init_app(app)
    app.register_blueprint(auth.bp)
    auth.init(app)
    app.register_blueprint(data.bp)
    app.add_url_rule('/', endpoint='index')
    app.register_blueprint(settings.bp)
    app.register_blueprint(alerts.bp)

    #from . import scrape
    #scrape.start_sniffing(app)

    alerts.init(app)
    scheduler = BackgroundScheduler()
    # TODO: every minute
    scheduler.add_job(alerts.check_for_alerts, 'interval', seconds=30)
    scheduler.start()

    return app
