import logging

from flask import Flask
from flask_cors import CORS

from config import Config
from controllers import ALL_BLUEPRINTS
from db.connection import close_db, init_schema
from middleware import error_handler


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    logging.basicConfig(
        level=getattr(logging, Config.LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )

    CORS(app, origins=Config.ALLOWED_ORIGINS)

    app.teardown_appcontext(close_db)

    for bp in ALL_BLUEPRINTS:
        app.register_blueprint(bp)

    error_handler.register(app)
    return app


app = create_app()


if __name__ == "__main__":
    init_schema()
    import os
    port = int(os.environ.get("PORT", "5000"))
    logging.getLogger(__name__).info("server starting on 0.0.0.0:%s", port)
    app.run(host="0.0.0.0", port=port, debug=Config.DEBUG)
