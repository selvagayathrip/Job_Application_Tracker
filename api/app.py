
import os
import logging

from flask import Flask
from marshmallow import ValidationError

from extensions import db
from utils.error_handler import error_response

from routes.application_routes import application_bp
from routes.resume_routes import resume_bp

from models.job import Job


app = Flask(__name__)

# Upload configuration
app.config["UPLOAD_FOLDER"] = os.path.join(
    os.getcwd(), "uploads"
)

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "postgresql://postgres:gayathri@localhost:5432/job_tracker_db"
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

# Initialize database
db.init_app(app)

# Register blueprints (only once)
app.register_blueprint(application_bp)
app.register_blueprint(resume_bp)

# Create database tables
with app.app_context():
    db.create_all()


@app.route('/')
def home():
    return "Job Application Tracker API is Running!"


# Error handlers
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
    app.logger.exception("Internal Server Error: %s", error)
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


if __name__ == '__main__':
    app.run(debug=True)
