import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app, get_db
from myClasses.film import Base, Links, Movie, Ratings, Tags

client = TestClient(app)


@pytest.fixture
def setup_database():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = Session()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture
def fake_db_data(setup_database):
    sample_movies = [
        Movie(
            movieId=1,
            title="Toy Story (1995)",
            genres="Adventure|Animation|Children|Comedy|Fantasy",
        ),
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
    session.add_all(sample_movies)
    session.flush()
    session.add_all(
        [
            *sample_links,
            *sample_ratings,
            *sample_tags,
        ]
    )
    session.commit()

    def _override_get_db():
        yield session

    app.dependency_overrides[get_db] = _override_get_db
    try:
        yield session
    finally:
        app.dependency_overrides.pop(get_db, None)


def test_get_movies(fake_db_data):
    response = client.get("/movies")
    assert response.status_code == 200
    assert len(response.json()) == 4
    assert len(fake_db_data.scalars(select(Movie)).all()) == 4


def test_get_links(fake_db_data):
    response = client.get("/links")
    assert response.status_code == 200
    assert len(response.json()) == 4
    assert len(fake_db_data.scalars(select(Links)).all()) == 4


def test_get_ratings(fake_db_data):
    response = client.get("/ratings")
    assert response.status_code == 200
    assert len(response.json()) == 6
    assert len(fake_db_data.scalars(select(Ratings)).all()) == 6


def test_get_tags(fake_db_data):
    response = client.get("/tags")
    assert response.status_code == 200
    assert len(response.json()) == 5
    assert len(fake_db_data.scalars(select(Tags)).all()) == 5


def test_create_movie(fake_db_data):
    response = client.post(
        "/movies",
        params={"movieId": 5, "title": "Inception (2010)", "genres": "Action|Sci-Fi"},
    )
    assert response.status_code == 200
    assert response.json()["movieId"] == 5
    assert fake_db_data.get(Movie, 5) is not None
    assert (
        client.post(
            "/movies",
            params={"movieId": 1, "title": "Dup", "genres": "Comedy"},
        ).status_code
        == 409
    )


def test_create_link(fake_db_data):
    client.post(
        "/movies",
        params={"movieId": 5, "title": "Inception (2010)", "genres": "Action|Sci-Fi"},
    )
    response = client.post(
        "/links",
        params={"movieId": 5, "imdbId": 1375666, "tmdbId": 27205},
    )
    assert response.status_code == 200
    assert response.json()["tmdbId"] == 27205
    assert fake_db_data.get(Links, 5) is not None
    assert (
        client.post(
            "/links",
            params={"movieId": 1, "imdbId": 114709, "tmdbId": 862},
        ).status_code
        == 409
    )


def test_create_rating(fake_db_data):
    response = client.post(
        "/ratings",
        params={"userId": 103, "movieId": 1, "rating": 5.0, "timestamp": 1700000700},
    )
    assert response.status_code == 200
    assert response.json()["rating"] == 5.0
    assert fake_db_data.get(Ratings, (103, 1)) is not None
    assert (
        client.post(
            "/ratings",
            params={
                "userId": 101,
                "movieId": 1,
                "rating": 2.0,
                "timestamp": 1700000800,
            },
        ).status_code
        == 409
    )


def test_create_tag(fake_db_data):
    response = client.post(
        "/tags",
        params={"userId": 101, "movieId": 1, "tag": "classic", "timestamp": 1700001500},
    )
    assert response.status_code == 200
    assert response.json()["tag"] == "classic"
    assert fake_db_data.get(Tags, (101, 1, "classic")) is not None
    assert (
        client.post(
            "/tags",
            params={
                "userId": 101,
                "movieId": 1,
                "tag": "pixar",
                "timestamp": 1700001600,
            },
        ).status_code
        == 409
    )


def test_get_movie(fake_db_data):
    response = client.get("/movies/1")
    assert response.status_code == 200
    assert response.json()["title"] == "Toy Story (1995)"
    assert client.get("/movies/999").status_code == 404


def test_get_link(fake_db_data):
    response = client.get("/links/1")
    assert response.status_code == 200
    assert response.json()["imdbId"] == 114709
    assert client.get("/links/999").status_code == 404


def test_get_rating(fake_db_data):
    response = client.get("/ratings/101/1")
    assert response.status_code == 200
    assert response.json()["rating"] == 4.5
    assert client.get("/ratings/999/999").status_code == 404


def test_get_tag(fake_db_data):
    response = client.get("/tags/101/1/pixar")
    assert response.status_code == 200
    assert response.json()["movieId"] == 1
    assert client.get("/tags/101/1/brak").status_code == 404


def test_update_movie(fake_db_data):
    response = client.put(
        "/movies/1",
        params={"title": "Toy Story Updated", "genres": "Animation"},
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Toy Story Updated"
    fake_db_data.expire_all()
    assert fake_db_data.get(Movie, 1).title == "Toy Story Updated"
    assert (
        client.put(
            "/movies/999",
            params={"title": "Brak", "genres": "Drama"},
        ).status_code
        == 404
    )


def test_update_link(fake_db_data):
    response = client.put(
        "/links/1",
        params={"movieId": 1, "imdbId": 114709, "tmdbId": 9999},
    )
    assert response.status_code == 200
    assert response.json()["tmdbId"] == 9999
    fake_db_data.expire_all()
    assert fake_db_data.get(Links, 1).tmdbId == 9999
    assert (
        client.put(
            "/links/999",
            params={"movieId": 999, "imdbId": 1, "tmdbId": 1},
        ).status_code
        == 404
    )


def test_update_rating(fake_db_data):
    response = client.put(
        "/ratings/101/1",
        params={"rating": 3.0, "timestamp": 1700000999},
    )
    assert response.status_code == 200
    assert response.json()["rating"] == 3.0
    fake_db_data.expire_all()
    assert fake_db_data.get(Ratings, (101, 1)).rating == 3.0
    assert (
        client.put(
            "/ratings/999/999",
            params={"rating": 3.0, "timestamp": 1700000999},
        ).status_code
        == 404
    )


def test_update_tag(fake_db_data):
    response = client.put(
        "/tags/101/1",
        params={"tag": "pixar", "timestamp": 1700001999},
    )
    assert response.status_code == 200
    assert response.json()["timestamp"] == 1700001999
    fake_db_data.expire_all()
    assert fake_db_data.get(Tags, (101, 1, "pixar")).timestamp == 1700001999
    assert (
        client.put(
            "/tags/101/1",
            params={"tag": "brak", "timestamp": 1700001999},
        ).status_code
        == 404
    )


def test_delete_movie(fake_db_data):
    response = client.delete("/movies/2")
    assert response.status_code == 200
    assert response.json()["message"] == "Movie deleted successfully"
    fake_db_data.expire_all()
    assert fake_db_data.get(Movie, 2) is None
    assert client.delete("/movies/999").status_code == 404


def test_delete_link(fake_db_data):
    response = client.delete("/links/2")
    assert response.status_code == 200
    assert response.json()["message"] == "Link deleted successfully"
    fake_db_data.expire_all()
    assert fake_db_data.get(Links, 2) is None
    assert client.delete("/links/999").status_code == 404


def test_delete_rating(fake_db_data):
    response = client.delete("/ratings/102/2")
    assert response.status_code == 200
    assert response.json()["message"] == "Rating deleted successfully"
    fake_db_data.expire_all()
    assert fake_db_data.get(Ratings, (102, 2)) is None
    assert client.delete("/ratings/999/999").status_code == 404


def test_delete_tag(fake_db_data):
    response = client.delete("/tags/101/1/pixar")
    assert response.status_code == 200
    assert response.json()["message"] == "Tag deleted successfully"
    fake_db_data.expire_all()
    assert fake_db_data.get(Tags, (101, 1, "pixar")) is None
    assert client.delete("/tags/101/1/brak").status_code == 404
