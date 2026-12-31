import os
import logging
from dotenv import load_dotenv
from flask_openapi3 import OpenAPI, Info
from flask_migrate import Migrate
from marshmallow import ValidationError
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_talisman import Talisman
from flask_cors import CORS
from routes.analytics_routes import analytics_bp
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from extensions import db, jwt, cache, mail
from models.job import TokenBlocklist
from api.services.reminder_service import start_scheduler
from routes.application_v1_routes import application_v1_bp
from routes.application_v2_routes import application_v2_bp
from routes.resume_routes import resume_bp
from routes.auth_routes import auth_bp
from routes.admin_routes import admin_bp
from routes.job_search_routes import job_search_bp
from routes.email_routes import email_bp
from utils.error_handler import error_response
load_dotenv(override=True)
def get_user_id():
    try:
        verify_jwt_in_request(optional=True)
        user_id = get_jwt_identity()

        if user_id:
            return str(user_id)

    except Exception:
        pass
    return get_remote_address()
def create_app(test_config=None):
    info = Info(
        title="Job Application Tracker API",
        version="1.0.0",
        description="API for managing job applications"
    )
    app = OpenAPI(
        __name__,
        info=info,
        doc_prefix="/swagger",
        security_schemes={
            "jwt": {
                "type": "http",
                "scheme": "bearer",
                "bearerFormat": "JWT"
            }
        },
        template_folder=os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "templates"
        )
    )
    app.config["UPLOAD_FOLDER"] = os.path.join(os.getcwd(), "uploads")
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")
    app.config["MAIL_SERVER"] = os.getenv("MAIL_SERVER", "smtp.gmail.com")
    app.config["MAIL_PORT"] = int(os.getenv("MAIL_PORT", 587))
    app.config["MAIL_USE_TLS"] = True
    app.config["MAIL_USE_SSL"] = False
    app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME")
    app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD")
    app.config["MAIL_DEFAULT_SENDER"] = os.getenv("MAIL_USERNAME")
    if test_config:
        app.config.update(test_config)
    logging.basicConfig(level=logging.INFO)
    db.init_app(app)
    Migrate(
        app,
        db,
        directory=os.path.join(os.path.dirname(__file__), "migrations")
    )
    app.config["CACHE_TYPE"] = "RedisCache"
    app.config["CACHE_REDIS_HOST"] = "localhost"
    app.config["CACHE_REDIS_PORT"] = 6379
    app.config["CACHE_REDIS_DB"] = 0
    app.config["CACHE_DEFAULT_TIMEOUT"] = 1800
    cache.init_app(app)
    mail.init_app(app)
    jwt.init_app(app)
    limiter = Limiter(
        key_func=get_user_id,
        default_limits=["100 per minute"],
        storage_uri="memory://"
    )
    limiter.init_app(app)
    Talisman(
        app,
        force_https=False,
        content_security_policy=None
    )
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": ["http://localhost:3000"]
            }
        }
    )
    @jwt.token_in_blocklist_loader
    def check_token(jwt_header, jwt_payload):
        token = TokenBlocklist.query.filter_by(
            jti=jwt_payload["jti"]
        ).first()
        return token is not None
    app.register_api(application_v1_bp)
    app.register_api(application_v2_bp)
    app.register_api(email_bp)
    app.register_blueprint(resume_bp)
    app.register_api(admin_bp)
    app.register_api(analytics_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(job_search_bp)
    @app.route("/")
    def home():
        return "Job Application Tracker API is Running!"
    @app.errorhandler(429)
    def rate_limit_error(error):
        return error_response(
            "Too Many Requests",
            "Rate limit exceeded. Try again later.",
            429
        )
    @app.errorhandler(400)
    def bad_request(error):
        return error_response("Bad Request", str(error.description), 400)
    @app.errorhandler(404)
    def not_found(error):
        return error_response(
            "Not Found",
            "The requested resource was not found",
            404
        )
    @app.errorhandler(500)
    def server_error(error):
        app.logger.exception("Server error: %s", error)
        return error_response(
            "Internal Server Error",
            "Something went wrong on the server",
            500
        )
    @app.errorhandler(ValidationError)
    def validation_error(error):
        return error_response(
            "Validation Failed",
            error.messages,
            400
        )
    return app
app = create_app()
if __name__ == "__main__":
    start_scheduler(app)
    app.run(debug=True, use_reloader=False)
