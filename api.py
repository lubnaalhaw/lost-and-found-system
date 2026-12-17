from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from test_lost_and_found import LostAndFoundService

app = FastAPI(title="Lost and Found API")
service = LostAndFoundService()


class ItemCreate(BaseModel):
    title: str
    status: str


@app.get("/")
def read_root():
    return {"message": "Lost and Found API is running"}


@app.post("/items", status_code=201)
def create_item(item: ItemCreate):
    try:
        return service.add_item(item.title, item.status)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/items")
def list_items():
    return service.items