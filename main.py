from fastapi import Depends, FastAPI, Query
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from typing import Annotated

from myClasses.film import Links, Movie, Ratings, Tags

from pydantic import BaseModel, ConfigDict

engine = create_engine("sqlite:///database.db", echo=True)
SessionLocal = sessionmaker(bind=engine)

app = FastAPI()

class MovieSchema(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    movieId: int | None = None
    title: str
    genres: str

class LinksSchema(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    movieId: int | None = None
    imdbId: str
    tmdbId: str


class Ratings(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    userId: int | None = None
    movieId: int | None = None
    rating: float
    timestamp: int


class Tags(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    userId: int | None = None
    movieId: int | None = None
    tag: str 
    timestamp: int


def get_db():
    with SessionLocal() as session:
        yield session


@app.get("/movies")
def get_movies(db: Session = Depends(get_db)):
    return db.scalars(select(Movie)).all()


@app.get("/links")
def get_links(db: Session = Depends(get_db)):
    return db.scalars(select(Links)).all()


@app.get("/ratings")
def get_ratings(db: Session = Depends(get_db)):
    return db.scalars(select(Ratings)).all()


@app.get("/tags")
def get_tags(db: Session = Depends(get_db)):
    return db.scalars(select(Tags)).all()


@app.post("/movies", response_model=MovieSchema)
def create_movie(movie: Annotated[MovieSchema, Query()], db: Session = Depends(get_db)):
    db_movie = Movie(title=movie.title, genres=movie.genres)
    db.add(db_movie)
    db.commit()
    db.refresh(db_movie)
    return db_movie


@app.post("/links")
def create_link(l: Annotated[LinksSchema, Query()], db: Session = Depends(get_db)):
    link = Links(movieId=l.movieId, imdbId=l.imdbId, tmdbId=l.tmdbId)
    db.add(link)
    db.commit()
    db.refresh(link)
    return link


@app.post("/ratings")
def create_rating(rating: float, timestamp: int, db: Session = Depends(get_db)):
    rating = Ratings(rating=rating, timestamp=timestamp)
    db.add(rating)
    db.commit()
    db.refresh(rating)
    return rating


@app.post("/tags")
def create_tag(timestamp: int, db: Session = Depends(get_db)):
    tag = Tags(timestamp=timestamp)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


@app.get("/movies/{movie_id}")
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.get(Movie, movie_id)
    if movie is None:
        return {"error": "Movie not found"}
    return movie


@app.get("/links/{movie_id}")
def get_link(movie_id: int, db: Session = Depends(get_db)):
    link = db.get(Links, movie_id)
    if link is None:
        return {"error": "Link not found"}
    return link


@app.get("/ratings/{user_id}")
def get_rating(user_id: int, db: Session = Depends(get_db)):
    rating = db.get(Ratings, user_id)
    if rating is None:
        return {"error": "Rating not found"}
    return rating


@app.get("/tags/{user_id}")
def get_tag(user_id: int, db: Session = Depends(get_db)):
    tag = db.get(Tags, user_id)
    if tag is None:
        return {"error": "Tag not found"}
    return tag


@app.put("/movies/{movie_id}")
def update_movie(movie_id: int, title: str, genres: str, db: Session = Depends(get_db)):
    movie = db.get(Movie, movie_id)
    if movie is None:
        return {"error": "Movie not found"}
    new_movie = Movie(title=title, genres=genres)
    for key, value in new_movie.__dict__.items():
        setattr(movie, key, value)
    db.commit()
    db.refresh(movie)
    return movie


@app.put("/links/{movie_id}")
def update_link(movie_id: int, imdbId: str, tmdbId: str, db: Session = Depends(get_db)):
    link = db.get(Links, movie_id)
    if link is None:
        return {"error": "Link not found"}
    new_link = Links(imdbId=imdbId, tmdbId=tmdbId)
    for key, value in new_link.__dict__.items():
        setattr(link, key, value)
    db.commit()
    db.refresh(link)
    return link


@app.put("/ratings/{user_id}")
def update_rating(
    user_id: int, rating: float, timestamp: int, db: Session = Depends(get_db)
):
    old_rating = db.get(Ratings, user_id)
    if old_rating is None:
        return {"error": "Rating not found"}
    new_rating = Ratings(rating=rating, timestamp=timestamp)
    for key, value in new_rating.__dict__.items():
        setattr(old_rating, key, value)
    db.commit()
    db.refresh(old_rating)
    return old_rating


@app.put("/tags/{user_id}")
def update_tag(user_id: int, timestamp: int, db: Session = Depends(get_db)):
    tag = db.get(Tags, user_id)
    if tag is None:
        return {"error": "Tag not found"}
    new_tag = Tags(timestamp=timestamp)
    for key, value in new_tag.__dict__.items():
        setattr(tag, key, value)
    db.commit()
    db.refresh(tag)
    return tag


@app.delete("/movies/{movie_id}")
def delete_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.get(Movie, movie_id)
    if movie is None:
        return {"error": "Movie not found"}
    db.delete(movie)
    db.commit()
    return {"message": "Movie deleted successfully"}


@app.delete("/links/{movie_id}")
def delete_link(movie_id: int, db: Session = Depends(get_db)):
    link = db.get(Links, movie_id)
    if link is None:
        return {"error": "Link not found"}
    db.delete(link)
    db.commit()
    return {"message": "Link deleted successfully"}


@app.delete("/ratings/{user_id}")
def delete_rating(user_id: int, db: Session = Depends(get_db)):
    rating = db.get(Ratings, user_id)
    if rating is None:
        return {"error": "Rating not found"}
    db.delete(rating)
    db.commit()
    return {"message": "Rating deleted successfully"}


@app.delete("/tags/{user_id}")
def delete_tag(user_id: int, db: Session = Depends(get_db)):
    tag = db.get(Tags, user_id)
    if tag is None:
        return {"error": "Tag not found"}
    db.delete(tag)
    db.commit()
    return {"message": "Tag deleted successfully"}
