from flask import Flask
from config import Config
from models import db
from routes import register_blueprints


def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)

    with app.app_context():
        db.create_all()

    register_blueprints(app)

    return app


app = create_app()

import os

import os

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)