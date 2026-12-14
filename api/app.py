
import os
import logging
from flask import Flask
from marshmallow import ValidationError

from extensions import db
from utils.error_handler import error_response
from routes.application_routes import application_bp
from routes.resume_routes import resume_bp


def create_app(test_config=None):

    app = Flask(__name__)

    app.config["UPLOAD_FOLDER"] = os.path.join(
        os.getcwd(), "uploads"
    )

    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

    app.config["SQLALCHEMY_DATABASE_URI"] = (
        "postgresql://postgres:gayathri@localhost:5432/job_tracker_db"
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Test configuration, if provided
    if test_config:
        app.config.update(test_config)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    db.init_app(app)

    app.register_blueprint(application_bp)
    app.register_blueprint(resume_bp)

    @app.route('/')
    def home():
        return "Job Application Tracker API is Running!"

    @app.errorhandler(400)
    def handle_bad_request(error):
        return error_response(
            "Bad Request", str(error.description), 400
        )

    @app.errorhandler(404)
    def handle_not_found(error):
        return error_response(
            "Not Found",
            "The requested resource was not found",
            404
        )

    @app.errorhandler(500)
    def handle_internal_error(error):
        app.logger.exception("Internal Server Error: %s", error)
        return error_response(
            "Internal Server Error",
            "Something went wrong on the server",
            500
        )

    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        return error_response(
            "Validation Failed", error.messages, 400
        )

    return app


app = create_app()


if __name__ == '__main__':
    app.run(debug=True)
