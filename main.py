import sqlite3
import bcrypt
import jwt
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel, Field
from database import get_connection,init_db
from datetime import datetime,timedelta,timezone
app = FastAPI()
init_db()
SECRET_KEY = "dev-secret-key-change-in-production"
ALGORITHM = "HS256"
class UserLogin(BaseModel):
    username:str
    password:str
@app.post("/login")
def login_user(user:UserLogin):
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
def list_users():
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
        raise HTTPException(status_code=400,detail="Username already exists")
    finally:
        conn.close()
    return{"message": "User saved securely", "username": user.username}