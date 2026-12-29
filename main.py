import sqlite3
import bcrypt
import jwt
from fastapi import Request
from fastapi import FastAPI,HTTPException,Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from pydantic import BaseModel, Field
from database import get_connection,init_db
from datetime import datetime,timedelta,timezone
app = FastAPI()
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
init_db()
import os 
from dotenv import load_dotenv
load_dotenv()
SECRET_KEY =os.environ["SECRET_KEY"]
ALGORITHM = "HS256"

security = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


class UserLogin(BaseModel):
    username:str
    password:str
@app.post("/login")
@limiter.limit("5/minute")
def login_user(request: Request, user: UserLogin):
    conn=get_connection()
    row=conn.execute(
        "SELECT id, username,password_hash FROM users WHERE username=?",
        (user.username,),
    ).fetchone()
    conn.close()

    if row is None or not bcrypt.checkpw(
        user.password.encode("utf-8"),
        row["password_hash"].encode("utf-8"),
    ):
        raise HTTPException(status_code=401,detail="Invalid username or password")
    expire=datetime.now(timezone.utc)+ timedelta(minutes=30)
    token_data = {"sub": row["username"], "user_id": row["id"], "exp": expire}
    token = jwt.encode(token_data, SECRET_KEY, algorithm=ALGORITHM)
    return {"access_token": token, "token_type": "bearer"}
class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=20)
    password: str = Field(min_length=8)
    age     : int = Field(ge=18,le=100)


@app.get("/")
def home():
    return {"message": "AppSec API is running"}


@app.get("/status")
def get_status():
    return {"status": "secure", "week": 2}


@app.get("/users/{user_id}")
def get_user(user_id: int):
    return {"user_id": user_id, "role": "student"}

@app.get("/users")
def list_users(current_user: dict = Depends(get_current_user)):
    conn = get_connection()
    rows = conn.execute("SELECT id, username, age FROM users").fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.post("/register")
def register_user(user: UserCreate):
    hashed=bcrypt.hashpw(user.password.encode("utf-8"),bcrypt.gensalt()).decode("utf-8")
    conn=get_connection()
    try:
        conn.execute(
          "INSERT INTO users (username, password_hash, age) VALUES (?, ?, ?)",
            (user.username, hashed, user.age),)
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    finally:
        conn.close()
    return{"message": "Registration request received"}

@app.get("/profile/{target_id}")
def get_profile(target_id: int, current_user: dict = Depends(get_current_user)):
    if current_user["user_id"] != target_id:
        raise HTTPException(
            status_code=403,
        )
    conn = get_connection()
    row = conn.execute(
        "SELECT id, username, age FROM users WHERE id = ?",
        (target_id,),
    ).fetchone()
    conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="User not found")

    return dict(row)