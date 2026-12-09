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


if __name__ == '__main__':
    app.run(debug=True)
