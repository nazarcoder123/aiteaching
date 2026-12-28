from datetime import datetime
from fastapi import FastAPI

app = FastAPI()

@app.get("/datetime")
def get_current_datetime() -> dict[str, str]:
    """To get the current date and time"""
    return {"datetime": datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")}

@app.get("/add")
def add_numbers(a: int, b: int) -> dict[str, int]:
    """To perform two numbers addition"""
    return {"result": a + b}