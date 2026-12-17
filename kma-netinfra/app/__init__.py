"""Khởi tạo ứng dụng Flask (Application Factory) cho KMA-NetInfra."""
import os

from flask import Flask

from .config import Config
from .controllers.api_controller import api_bp
from .controllers.web_controller import web_bp
from .database import close_db, init_db
from .engine.poller import MonitoringPoller


def create_app(config=None):
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(Config)
    if config:
        if isinstance(config, dict):
            app.config.update(config)
        else:
            app.config.from_object(config)

    app.teardown_appcontext(close_db)
    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp)

    db_path = app.config["DB_PATH"]
    if not os.path.exists(db_path):
        init_db(db_path)

    app.poller = None
    if app.config.get("POLLER_ENABLED", False):
        poller = MonitoringPoller(db_path, app.config.get("POLL_INTERVAL_SEC", 30))
        poller.start()
        app.poller = poller

    return app
