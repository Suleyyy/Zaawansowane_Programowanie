from fastapi import Depends, FastAPI, Query, HTTPException
from sqlalchemy import create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker
from typing import Annotated

from myClasses.film import Links, Movie, Ratings, Tags

from pydantic import BaseModel, ConfigDict

engine = create_engine("sqlite:///database.db", echo=True)
SessionLocal = sessionmaker(bind=engine)

app = FastAPI()


class MovieSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    movieId: int | None = None
    title: str
    genres: str


class LinksSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    movieId: int
    imdbId: int
    tmdbId: int


class RatingsSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    userId: int
    movieId: int
    rating: float
    timestamp: int


class TagsSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    userId: int
    movieId: int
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


@app.post("/movies")
def create_movie(movie: Annotated[MovieSchema, Query()], db: Session = Depends(get_db)):
    db_movie = Movie(movieId=movie.movieId, title=movie.title, genres=movie.genres)
    db.add(db_movie)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=f"Movie with movieId={movie.movieId} already exists",
        ) from exc
    db.refresh(db_movie)
    return db_movie


@app.post("/links")
def create_link(l: Annotated[LinksSchema, Query()], db: Session = Depends(get_db)):
    link = Links(movieId=l.movieId, imdbId=l.imdbId, tmdbId=l.tmdbId)
    db.add(link)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=f"Link with movieId={l.movieId} already exists",
        ) from exc
    db.refresh(link)
    return link


@app.post("/ratings")
def create_rating(r: Annotated[RatingsSchema, Query()], db: Session = Depends(get_db)):
    rating = Ratings(
        userId=r.userId, movieId=r.movieId, rating=r.rating, timestamp=r.timestamp
    )
    db.add(rating)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=f"Rating for userId={r.userId}, movieId={r.movieId} already exists or movie does not exist",
        ) from exc
    db.refresh(rating)
    return rating


@app.post("/tags")
def create_tag(t: Annotated[TagsSchema, Query()], db: Session = Depends(get_db)):
    tag = Tags(userId=t.userId, movieId=t.movieId, tag=t.tag, timestamp=t.timestamp)
    db.add(tag)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=f"Tag '{t.tag}' for userId={t.userId}, movieId={t.movieId} already exists or movie does not exist",
        ) from exc
    db.refresh(tag)
    return tag


@app.get("/movies/{movie_id}")
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.get(Movie, movie_id)
    if movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie


@app.get("/links/{movie_id}")
def get_link(movie_id: int, db: Session = Depends(get_db)):
    link = db.get(Links, movie_id)
    if link is None:
        raise HTTPException(status_code=404, detail="Link not found")
    return link


@app.get("/ratings/{user_id}/{movie_id}")
def get_rating(user_id: int, movie_id: int, db: Session = Depends(get_db)):
    rating = db.get(Ratings, (user_id, movie_id))
    if rating is None:
        raise HTTPException(status_code=404, detail="Rating not found")
    return rating


@app.get("/tags/{user_id}/{movie_id}/{tag}")
def get_tag(user_id: int, movie_id: int, tag: str, db: Session = Depends(get_db)):
    db_tag = db.get(Tags, (user_id, movie_id, tag))
    if db_tag is None:
        raise HTTPException(status_code=404, detail="Tag not found")
    return db_tag


@app.put("/movies/{movie_id}")
def update_movie(
    movie_id: int,
    payload: Annotated[MovieSchema, Query()],
    db: Session = Depends(get_db),
):
    movie = db.get(Movie, movie_id)
    if movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")

    movie.title = payload.title
    movie.genres = payload.genres

    db.commit()
    db.refresh(movie)
    return movie


@app.put("/links/{movie_id}")
def update_link(
    movie_id: int,
    payload: Annotated[LinksSchema, Query()],
    db: Session = Depends(get_db),
):
    link = db.get(Links, movie_id)
    if link is None:
        raise HTTPException(status_code=404, detail="Link not found")

    link.imdbId = payload.imdbId
    link.tmdbId = payload.tmdbId

    db.commit()
    db.refresh(link)
    return link


@app.put("/ratings/{user_id}/{movie_id}")
def update_rating(
    user_id: int,
    movie_id: int,
    rating: float,
    timestamp: int,
    db: Session = Depends(get_db),
):
    old_rating = db.get(Ratings, (user_id, movie_id))
    if old_rating is None:
        raise HTTPException(status_code=404, detail="Rating not found")

    old_rating.rating = rating
    old_rating.timestamp = timestamp

    db.commit()
    db.refresh(old_rating)
    return old_rating


@app.put("/tags/{user_id}/{movie_id}")
def update_tag(
    user_id: int,
    movie_id: int,
    tag: str,
    timestamp: int,
    db: Session = Depends(get_db),
):

    db_tag = db.get(Tags, (user_id, movie_id, tag))
    if db_tag is None:
        raise HTTPException(status_code=404, detail="Tag not found")

    db_tag.timestamp = timestamp

    db.commit()
    db.refresh(db_tag)
    return db_tag


@app.delete("/movies/{movie_id}")
def delete_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.get(Movie, movie_id)
    if movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")
    db.delete(movie)
    db.commit()
    return {"message": "Movie deleted successfully"}


@app.delete("/links/{movie_id}")
def delete_link(movie_id: int, db: Session = Depends(get_db)):
    link = db.get(Links, movie_id)
    if link is None:
        raise HTTPException(status_code=404, detail="Link not found")
    db.delete(link)
    db.commit()
    return {"message": "Link deleted successfully"}


@app.delete("/ratings/{user_id}/{movie_id}")
def delete_rating(user_id: int, movie_id: int, db: Session = Depends(get_db)):
    rating = db.get(Ratings, (user_id, movie_id))
    if rating is None:
        raise HTTPException(status_code=404, detail="Rating not found")
    db.delete(rating)
    db.commit()
    return {"message": "Rating deleted successfully"}


@app.delete("/tags/{user_id}/{movie_id}/{tag}")
def delete_tag(user_id: int, movie_id: int, tag: str, db: Session = Depends(get_db)):
    db_tag = db.get(Tags, (user_id, movie_id, tag))
    if db_tag is None:
        raise HTTPException(status_code=404, detail="Tag not found")
    db.delete(db_tag)
    db.commit()
    return {"message": "Tag deleted successfully"}
