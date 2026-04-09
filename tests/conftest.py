"""Configuration and fixtures for pytest."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import fakeredis
from fastapi.testclient import TestClient

from app.main import app
from app.models.base import Base
from app.core.dependencies import get_db, get_redis
from app.models.user import Role, User
from app.core.security import hash_password, create_access_token
import uuid

# In-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db_session():
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    yield session
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture
def fake_redis_client():
    return fakeredis.FakeRedis()

@pytest.fixture
def client(db_session, fake_redis_client):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
            
    def override_get_redis():
        return fake_redis_client

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_redis] = override_get_redis
    
    with TestClient(app) as test_client:
        yield test_client
        
    app.dependency_overrides.clear()

@pytest.fixture
def seed_roles(db_session):
    roles = [
        Role(id=1, role_name="super_admin"),
        Role(id=2, role_name="admin_a"),
        Role(id=3, role_name="admin_b"),
        Role(id=4, role_name="survey_supervisor"),
        Role(id=5, role_name="surveyor"),
    ]
    for r in roles:
        db_session.merge(r)
    db_session.commit()
    return roles

@pytest.fixture
def super_admin_user(db_session, seed_roles):
    u = User(
        id=uuid.uuid4(), name="Super Admin", email="super@example.com", phone="1000000000",
        password_hash=hash_password("password"), role_id=1, status="active"
    )
    db_session.add(u)
    db_session.commit()
    return u

@pytest.fixture
def surveyor_user(db_session, seed_roles):
    u = User(
        id=uuid.uuid4(), name="Surveyor A", email="surveyor@example.com", phone="2000000000",
        password_hash=hash_password("password"), role_id=5, status="active"
    )
    db_session.add(u)
    db_session.commit()
    return u

@pytest.fixture
def admin_a_user(db_session, seed_roles):
    u = User(
        id=uuid.uuid4(), name="Admin A", email="admin_a@example.com", phone="3000000000",
        password_hash=hash_password("password"), role_id=2, status="active"
    )
    db_session.add(u)
    db_session.commit()
    return u

@pytest.fixture
def survey_supervisor_user(db_session, seed_roles):
    u = User(
        id=uuid.uuid4(), name="Survey Supervisor", email="supervisor@example.com", phone="4000000000",
        password_hash=hash_password("password"), role_id=4, status="active"
    )
    db_session.add(u)
    db_session.commit()
    return u

@pytest.fixture
def super_admin_token(client, super_admin_user):
    token = create_access_token({"sub": str(super_admin_user.id), "role": "super_admin"})
    return f"Bearer {token}"

@pytest.fixture
def surveyor_token(client, surveyor_user):
    token = create_access_token({"sub": str(surveyor_user.id), "role": "surveyor"})
    return f"Bearer {token}"

@pytest.fixture
def admin_token(client, admin_a_user):
    token = create_access_token({"sub": str(admin_a_user.id), "role": "admin_a"})
    return f"Bearer {token}"

@pytest.fixture
def sample_survey(db_session, admin_a_user):
    from app.models.survey import Survey, Question, QuestionOption
    s = Survey(
        id=uuid.uuid4(), title="Test Survey", description="Desc",
        created_by=admin_a_user.id, status="draft", version=1
    )
    db_session.add(s)
    db_session.commit()
    return s
