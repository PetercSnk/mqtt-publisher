from flask import Flask

from config import Config
from app.extensions import db, bootstrap, csrf, mqtt, scheduler


def createApp():
    """Flask application factory. Creates and configures the flask application.
    """
    app = Flask(__name__)
    app.config.from_object(Config)

    bootstrap.init_app(app)
    csrf.init_app(app)
    mqtt.init_app(app)
    db.init_app(app)
    scheduler.init_app(app)
    scheduler.start()

    from app.publish.logging import (
            publishHandler,
            connectHandler,
            disconnectHandler
    )

    from app.models.publish import Topic, Automate, History
    with app.app_context():
        db.create_all()

    from app.publish import publish, utility
    app.register_blueprint(publish)

    from app.errors import errors
    app.register_blueprint(errors)

    return app
