import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models import Base, User
from main import app, get_db, hash_pw


@pytest.fixture()
def client(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path}/test.db", connect_args={"check_same_thread": False})
    SessionTest = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    with SessionTest() as db:
        db.add(User(username="admin", password_hash=hash_pw("admin123"), roles=["ROLE_ADMIN"]))
        db.commit()

    def override_get_db():
        db = SessionTest()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def admin_token(client: TestClient) -> str:
    r = client.post("/login", json={"username": "admin", "password": "admin123"})
    assert r.status_code == 200
    return r.json()["access_token"]


def test_login_success_and_failure(client: TestClient):
    ok = client.post("/login", json={"username": "admin", "password": "admin123"})
    assert ok.status_code == 200
    assert "access_token" in ok.json()

    bad = client.post("/login", json={"username": "admin", "password": "zle-haslo"})
    assert bad.status_code == 401


def test_create_user_permissions(client: TestClient, admin_token: str):
    no_auth = client.post("/users", json={"username": "u1", "password": "p1", "roles": ["ROLE_USER"]})
    assert no_auth.status_code == 401

    created = client.post(
        "/users",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"username": "u1", "password": "p1", "roles": ["ROLE_USER"]},
    )
    assert created.status_code == 201
    assert created.json()["username"] == "u1"

    user_login = client.post("/login", json={"username": "u1", "password": "p1"})
    assert user_login.status_code == 200
    user_token = user_login.json()["access_token"]

    forbidden = client.post(
        "/users",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"username": "u2", "password": "p2", "roles": ["ROLE_USER"]},
    )
    assert forbidden.status_code == 403


def test_user_details(client: TestClient, admin_token: str):
    assert client.get("/user_details").status_code == 401

    r = client.get("/user_details", headers={"Authorization": f"Bearer {admin_token}"})
    assert r.status_code == 200
    assert r.json()["sub"] == "admin"
    assert "ROLE_ADMIN" in r.json()["roles"]