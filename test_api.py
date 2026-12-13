import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app
from myClasses.film import Base, Links, Movie, Ratings, Tags

client = TestClient(app)

@pytest.fixture
def setup_database():
    engine = create_engine('sqlite://')
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

@pytest.fixture
def fake_db_data(setup_database):
    sample_movies = [
    Movie(movieId=1, title="Toy Story (1995)", genres="Adventure|Animation|Children|Comedy|Fantasy"),
    Movie(movieId=2, title="Jumanji (1995)", genres="Adventure|Children|Fantasy"),
    Movie(movieId=3, title="Heat (1995)", genres="Action|Crime|Thriller"),
    Movie(movieId=4, title="Matrix, The (1999)", genres="Action|Sci-Fi|Thriller"),
    ]

    sample_links = [
        Links(movieId=1, imdbId=114709, tmdbId=862),
        Links(movieId=2, imdbId=113497, tmdbId=8844),
        Links(movieId=3, imdbId=113277, tmdbId=949),
        Links(movieId=4, imdbId=133093, tmdbId=603),
    ]

    sample_ratings = [
        Ratings(userId=101, movieId=1, rating=4.5, timestamp=1700000100),
        Ratings(userId=101, movieId=4, rating=5.0, timestamp=1700000200),
        Ratings(userId=102, movieId=1, rating=4.0, timestamp=1700000300),
        Ratings(userId=102, movieId=2, rating=3.5, timestamp=1700000400),
        Ratings(userId=102, movieId=3, rating=4.5, timestamp=1700000500),
        Ratings(userId=103, movieId=4, rating=4.5, timestamp=1700000600),
    ]

    sample_tags = [
        Tags(userId=101, movieId=1, tag="pixar", timestamp=1700001100),
        Tags(userId=101, movieId=1, tag="nostalgia", timestamp=1700001150),
        Tags(userId=101, movieId=4, tag="cyberpunk", timestamp=1700001200),
        Tags(userId=102, movieId=3, tag="heist", timestamp=1700001300),
        Tags(userId=103, movieId=4, tag="bullet time", timestamp=1700001400),
    ]

    session = setup_database

    session.add_all([
        *sample_movies,
        *sample_links,
        *sample_ratings,
        *sample_tags,
    ])
    session.commit()

    yield session

def test_get_movies(fake_db_data):
    response = client.get("/movies")
    assert response.status_code == 200

def test_get_links(fake_db_data):
    pass

def test_get_ratings(fake_db_data):
    pass

def test_get_tags(fake_db_data):
    pass

def test_create_movie(fake_db_data):
    pass

def test_create_link(fake_db_data):
    pass

def test_create_rating(fake_db_data):
    pass

def test_create_tag(fake_db_data):
    pass

def test_get_movie(fake_db_data):
    pass

def test_get_link(fake_db_data):
    pass

def test_get_rating(fake_db_data):
    pass

def test_get_tag(fake_db_data):
    pass

def test_update_movie(fake_db_data):
    pass

def test_update_link(fake_db_data):
    pass

def test_update_rating(fake_db_data):
    pass

def test_update_tag(fake_db_data):
    pass

def test_delete_movie(fake_db_data):
    pass

def test_delete_link(fake_db_data):
    pass

def test_delete_rating(fake_db_data):
    pass

def test_delete_tag(fake_db_data):
    pass
