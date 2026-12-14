
import factory
from models.job import User, JobApplication, ApplicationStatus
from extensions import db


class UserFactory(factory.alchemy.SQLAlchemyModelFactory):

    class Meta:
        model = User
        sqlalchemy_session_persistence = "commit"
        sqlalchemy_session = db.session

    username = factory.Sequence(lambda n: f"user{n}")
    email = factory.Sequence(lambda n: f"user{n}@test.com")
    password_hash = "test_password"


class ApplicationFactory(factory.alchemy.SQLAlchemyModelFactory):

    class Meta:
        model = JobApplication
        sqlalchemy_session_persistence = "commit"
        sqlalchemy_session = db.session

    company = factory.Sequence(lambda n: f"Company{n}")
    role = "Python Developer"
    status = ApplicationStatus.APPLIED
    user = factory.SubFactory(UserFactory)
