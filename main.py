import sqlite3
import bcrypt
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel, Field
from database import get_connection,init_db
app = FastAPI()
init_db()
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