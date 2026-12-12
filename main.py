from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()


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


@app.post("/register")
def register_user(user: UserCreate):
    return {"message": "User created", "username": user.username,"age":user.age}