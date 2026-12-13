from sqlalchemy import create_engine

from myClasses.film import Base


def init_db():
    engine = create_engine("sqlite:///database.db", echo=True)

    Base.metadata.create_all(bind=engine)
    print("Tabele utworzone.")
