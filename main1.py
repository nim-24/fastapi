import uvicorn
from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import redis
from typing import List, Annotated
from services.redis_stats import r, init_visits, get_visits, increment_visit


app = FastAPI()

# Define Item model
class Item(BaseModel):
    name: str
    price: float

class User(BaseModel):
    name: str
    items: dict[str, Item]
#
# class Admin(User):
#     password: str

# Temporary in-memory storage
items = {}
user = User(name="Base", items=items)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

r = redis.Redis(host="localhost",
                port=6379,
                db=0,
                decode_responses=True,
                socket_timeout=5)

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    connected = r.ping()
    if connected:
        print("подключение к редис установлена")
    else:
        print("не удалось подключиться к редис")
    message = user.items
    return templates.TemplateResponse(request, "index.html", {"message": message})

@app.post("/upload/")
async def upload_files(files: Annotated[List[UploadFile], File(description="Upload multiple files")]):
    results = []
    for file in files:
        content = await file.read()
        with open(file.filename, "wb") as f:
            f.write(content)
        results.append({"filename": file.filename, "size": len(content)})
    return {"message": "Files uploaded successfully", "files": results}

# CREATE
@app.post("/items/")
async def create_item(item: Item):
    item_id = len(items) + 1
    items[item_id] = item
    return {"id": item_id, "item": item}

# READ
@app.get("/items/{item_id}")
async def read_item(item_id: int):
    return items.get(item_id, {"error": "Item not found"})

# UPDATE
@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item):
    if item_id in items:
        items[item_id] = item
        return {"message": "Item updated", "item": item}
    return {"error": "Item not found"}

# DELETE
@app.delete("/items/{item_id}")
async def delete_item(item_id: int):
    if item_id in items:
        deleted_item = items.pop(item_id)
        return {"message": "Item deleted", "item": deleted_item}
    return {"error": "Item not found"}

@app.post("/stats/visit")
def increment_visit_route():
    new_count = increment_visit()
    return {"visits": new_count}


@app.get("/stats/visits")
def get_visits_route():
    count = get_visits()
    return {"visits": count}


@app.on_event("startup")
def startup_event():
    init_visits()


if __name__ == "__main__":
    uvicorn.run(app)
