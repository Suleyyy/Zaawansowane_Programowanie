from fastapi import Depends, FastAPI
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from myClasses.film import Links, Movie, Ratings, Tags

engine = create_engine("sqlite:///database.db", echo=True)
SessionLocal = sessionmaker(bind=engine)

app = FastAPI()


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
