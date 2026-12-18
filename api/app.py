import os
import logging
from flask_openapi3 import OpenAPI, Info
from marshmallow import ValidationError
from extensions import db, jwt, cache
from models.job import TokenBlocklist
from routes.job_search_routes import job_search_bp
from utils.error_handler import error_response
from routes.application_routes import application_bp
from routes.resume_routes import resume_bp
from routes.auth_routes import auth_bp
def create_app(test_config=None):
    info = Info(
        title="Job Application Tracker API",
        version="1.0.0",
        description="API for managing job applications"
    )
    jwt_scheme = {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT"
    }
    app = OpenAPI(
        __name__,
        info=info,
        doc_prefix="/swagger",
        security_schemes={"jwt": jwt_scheme}
    )
    # APP CONFIGURATION
    app.config["UPLOAD_FOLDER"] = os.path.join(
        os.getcwd(), "uploads"
    )
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL",
        "postgresql://postgres:admin123@localhost:5432/job_tracker_db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JWT_SECRET_KEY"] = os.environ.get(
        "JWT_SECRET_KEY",
        "dev-secret-change-this"
    )

    if test_config:
        app.config.update(test_config)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    # DATABASE SETUP
    db.init_app(app)
    app.config["CACHE_TYPE"] = "RedisCache"
    app.config["CACHE_REDIS_HOST"] = "localhost"
    app.config["CACHE_REDIS_PORT"] = 6379
    app.config["CACHE_REDIS_DB"] = 0
    app.config["CACHE_DEFAULT_TIMEOUT"] = 1800
    cache.init_app(app)

    # JWT SETUP
    jwt.init_app(app)

    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        jti = jwt_payload["jti"]

        token = TokenBlocklist.query.filter_by(
            jti=jti
        ).first()

        return token is not None

    # REGISTER BLUEPRINTS
    app.register_api(application_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(job_search_bp)


    # HOME ROUTE
    @app.route("/")
    def home():
        return "Job Application Tracker API is Running!"

    # ERROR HANDLERS
    @app.errorhandler(400)
    def handle_bad_request(error):
        return error_response(
            "Bad Request",
            str(error.description),
            400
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
        app.logger.exception(
            "Internal Server Error: %s",
            error
        )

        return error_response(
            "Internal Server Error",
            "Something went wrong on the server",
            500
        )

    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        return error_response(
            "Validation Failed",
            error.messages,
            400
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)

