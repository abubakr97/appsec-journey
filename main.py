from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "AppSec API is running"}
@app.get("/status")
def get_status():
    return{"status": "secure", "week": 2}

@app.get("/users/{user_id}")
def get_user(user_id: int):
    return {"user_id": user_id, "role": "student"}