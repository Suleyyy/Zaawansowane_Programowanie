from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import ForeignKey


class Base(DeclarativeBase):
    pass


class Movie(Base):
    __tablename__ = "movies"

    movieId: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    genres: Mapped[str]


class Links(Base):
    __tablename__ = "links"

    movieId: Mapped[int] = mapped_column(
        ForeignKey("movies.movieId", ondelete="CASCADE"),
        primary_key=True,
    )
    imdbId: Mapped[int]
    tmdbId: Mapped[int]


class Ratings(Base):
    __tablename__ = "ratings"

    userId: Mapped[int] = mapped_column(primary_key=True)
    movieId: Mapped[int] = mapped_column(
        ForeignKey("movies.movieId", ondelete="CASCADE"),
        primary_key=True,
    )
    rating: Mapped[float]
    timestamp: Mapped[int]


class Tags(Base):
    __tablename__ = "tags"

    userId: Mapped[int] = mapped_column(primary_key=True)
    movieId: Mapped[int] = mapped_column(
        ForeignKey("movies.movieId", ondelete="CASCADE"),
        primary_key=True,
    )
    tag: Mapped[str] = mapped_column(primary_key=True)
    timestamp: Mapped[int]
