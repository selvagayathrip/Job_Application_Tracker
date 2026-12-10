from utils.error_handler import error_response
from marshmallow import ValidationError
import logging
from flask import Flask
from extensions import db
from routes.application_routes import application_bp

app = Flask(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

app.config['SQLALCHEMY_DATABASE_URI'] = (
    "postgresql://postgres:gayathri@localhost:5432/job_tracker_db"
)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
app.register_blueprint(application_bp)
from models.job import Job
with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return "Job Application Tracker API is Running!"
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
