from datetime import datetime, timedelta, timezone
from typing import List
import bcrypt
import jwt
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from models import SessionLocal, User

SECRET_KEY = "Lorem-ipsumu-dolor-sit-amet-quam"
ALGORITHM = "HS256"
security = HTTPBearer()
app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def hash_pw(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def check_pw(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


def make_token(user: User) -> str:
    payload = {
        "sub": user.username,
        "roles": user.roles,
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_payload(creds: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    try:
        return jwt.decode(creds.credentials, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token wygasł")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Nieprawidłowy token")


def require_admin(payload: dict = Depends(get_payload)) -> dict:
    if "ROLE_ADMIN" not in payload.get("roles", []):
        raise HTTPException(status_code=403, detail="Wymagana rola ROLE_ADMIN")
    return payload


class LoginIn(BaseModel):
    username: str
    password: str


class UserIn(BaseModel):
    username: str
    password: str
    roles: List[str] = Field(default_factory=lambda: ["ROLE_USER"])


@app.post("/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()
    if not user or not check_pw(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Błędny login lub hasło")
    return {"access_token": make_token(user), "token_type": "bearer"}


@app.post("/users", status_code=201)
def create_user(
    data: UserIn,
    db: Session = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=409, detail="Użytkownik już istnieje")
    user = User(
        username=data.username, password_hash=hash_pw(data.password), roles=data.roles
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "username": user.username, "roles": user.roles}


@app.get("/user_details")
def user_details(payload: dict = Depends(get_payload)):
    return payload
