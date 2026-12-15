
import os
import logging
from flask import Flask
from marshmallow import ValidationError
from extensions import db, jwt
from models.job import TokenBlocklist
from utils.error_handler import error_response
from routes.application_routes import application_bp
from routes.resume_routes import resume_bp
from routes.auth_routes import auth_bp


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
    app.config["JWT_SECRET_KEY"] = os.environ.get(
        "JWT_SECRET_KEY", "dev-secret-change-this"
    )

    if test_config:
        app.config.update(test_config)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    db.init_app(app)
    jwt.init_app(app)
    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        jti = jwt_payload["jti"]

        token = TokenBlocklist.query.filter_by(
            jti=jti
        ).first()

        return token is not None

    app.register_blueprint(application_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(auth_bp)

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
