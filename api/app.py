
from flask import Flask
from extensions import db

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = (
    
)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
from models.job import Job
with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return "Job Application Tracker API is Running!"


if __name__ == '__main__':
    app.run(debug=True)
