import csv
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from myClasses.film import Base, Movie, Links, Ratings, Tags

engine = create_engine("sqlite:///database.db", echo=False)


def load_csv(session: Session, table_name: str) -> int:
    csv_path = f"data/{table_name}.csv"

    objects = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if not row:
                continue

            if table_name == "movies":
                objects.append(Movie(movieId=int(row[0]), title=row[1], genres=row[2]))
            elif table_name == "links":
                objects.append(Links(movieId=int(row[0]), imdbId=row[1], tmdbId=row[2]))
            elif table_name == "ratings":
                objects.append(
                    Ratings(
                        userId=int(row[0]),
                        movieId=int(row[1]),
                        rating=float(row[2]),
                        timestamp=int(row[3]),
                    )
                )
            elif table_name == "tags":
                objects.append(
                    Tags(
                        userId=int(row[0]),
                        movieId=int(row[1]),
                        tag=row[2],
                        timestamp=int(row[3]),
                    )
                )

    session.add_all(objects)
    return len(objects)


tables = ["movies", "links", "ratings", "tags"]

with Session(engine) as session:
    for table_name in tables:
        inserted = load_csv(session, table_name)
        session.commit()
        print(f"[OK] {table_name}: dodano {inserted} wierszy")
