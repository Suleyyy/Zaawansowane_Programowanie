from typing import List
import bcrypt
from sqlalchemy import JSON, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

engine = create_engine(
    "sqlite:///database.db", connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    username: Mapped[str] = mapped_column(
        String(100), unique=True, index=True, nullable=False
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    roles: Mapped[List[str]] = mapped_column(
        JSON,
        nullable=False,
        default=lambda: ["ROLE_USER"],
    )


Base.metadata.create_all(bind=engine)

with SessionLocal() as db:
    if db.query(User).first() is None:
        pw = bcrypt.hashpw(b"admin123", bcrypt.gensalt()).decode()
        db.add(User(username="admin", password_hash=pw, roles=["ROLE_ADMIN"]))
        db.commit()
