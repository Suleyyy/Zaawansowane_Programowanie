from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column


class Base(DeclarativeBase):
    pass


class Movie(Base):
    __tablename__ = "movies"

    movieId: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    genres: Mapped[str]


class Links(Base):
    __tablename__ = "links"

    movieId: Mapped[int] = mapped_column(primary_key=True)
    imdbId: Mapped[str]
    tmdbId: Mapped[str]


class Ratings(Base):
    __tablename__ = "ratings"

    userId: Mapped[int] = mapped_column(primary_key=True)
    movieId: Mapped[int] = mapped_column(primary_key=True)
    rating: Mapped[float]
    timestamp: Mapped[int]


class Tags(Base):
    __tablename__ = "tags"

    userId: Mapped[int] = mapped_column(primary_key=True)
    movieId: Mapped[int] = mapped_column(primary_key=True)
    tag: Mapped[str] = mapped_column(primary_key=True)
    timestamp: Mapped[int]
