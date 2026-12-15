from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

test_engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSession = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)
Base.metadata.create_all(bind=test_engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)


def test_create_and_match_job():
    response = client.post("/jobs", json={
        "title": "Python API Intern", "company": "Test Co", "location": "Remote",
        "description": "Build FastAPI services and SQL integrations.",
        "required_skills": ["Python", "FastAPI", "SQL"], "salary_min": 500000,
        "salary_max": 700000, "remote": True, "employment_type": "Internship"
    })
    assert response.status_code == 201
    result = client.post("/match", json={"skills": ["Python", "FastAPI"], "remote_only": True})
    assert result.status_code == 200
    assert result.json()["matches"][0]["job"]["title"] == "Python API Intern"
