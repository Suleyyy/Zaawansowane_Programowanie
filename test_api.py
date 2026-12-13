import pytest
from fastapi.testclient import TestClient
from main import app
from initDB import init_db

client = TestClient(app)

@pytest.fixture
def setup_database():
    init_db('fake_database')

def test_get_movies():
    response = client.get("/movies")
    assert response.status_code == 200

def test_get_links():
    pass

def test_get_ratings():
    pass

def test_get_tags():
    pass

def test_create_movie():
    pass

def test_create_link():
    pass

def test_create_rating():
    pass

def test_create_tag():
    pass

def test_get_movie():
    pass

def test_get_link():
    pass

def test_get_rating():
    pass

def test_get_tag():
    pass

def test_update_movie():
    pass

def test_update_link():
    pass

def test_update_rating():
    pass

def test_update_tag():
    pass

def test_delete_movie():
    pass

def test_delete_link():
    pass

def test_delete_rating():
    pass

def test_delete_tag():
    pass
