from sqlalchemy import create_engine

from myClasses.film import Base


def init_db(name='database'):
    engine = create_engine(f"sqlite:///{name}.db", echo=True)

    Base.metadata.create_all(bind=engine)
    print("Tabele utworzone.")

init_db()