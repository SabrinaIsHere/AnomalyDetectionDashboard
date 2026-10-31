import os
from flask import Flask
from flask_apscheduler import APScheduler

def create_app(test_config=None):
    # Create and configure app
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY='dev',
        DATABASE=os.path.join(app.instance_path, 'anomaly_detector.sqlite')
    )

    if test_config is None:
        # Load instance config if it exists, when not testing
        app.config.from_pyfile('config.py', silent=True)
    else:
        # Load test config
        app.config.from_mapping(test_config)

    # Ensure instance folder exists
    os.makedirs(app.instance_path, exist_ok=True)

    from . import db, auth, data
    db.init_app(app)
    app.register_blueprint(auth.bp)
    app.register_blueprint(data.bp)
    app.add_url_rule('/', endpoint='index')

    from . import scrape
    scrape.start_sniffing(app)

    scheduler = APScheduler()
    scheduler.add_job(func=data.gen_charts, id='job', trigger='interval', seconds=1)
    scheduler.start()
    
    return app
