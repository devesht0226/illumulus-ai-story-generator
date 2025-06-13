# tests/test_database.py
import pytest
import tempfile
from modules.db.models import Feedback, Base, get_session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

@pytest.fixture
def temp_db(tmp_path):
    db_file = tmp_path / "test.db"
    engine = create_engine(f"sqlite:///{db_file}")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return Session()

def test_feedback_model_crud(temp_db):
    session = temp_db
    fb = Feedback(session_id=1, rating=5, comments="Great story!")
    session.add(fb)
    session.commit()
    stored = session.query(Feedback).filter_by(session_id=1).one()
    assert stored.rating == 5
