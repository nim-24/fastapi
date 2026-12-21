from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4

from fastapi import Depends, FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, ConfigDict, Field
from services import redis_service
from sqlalchemy import Column, ForeignKey, String, Table, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship, sessionmaker

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
engine = create_engine(f"sqlite:///{BASE_DIR / 'items.db'}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)



class Base(DeclarativeBase):
    pass


user_items = Table(
    "user_items", Base.metadata,
    Column("user_id", ForeignKey("users.id"), primary_key=True),
    Column("item_id", ForeignKey("items.id"), primary_key=True),
)


class UserRecord(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    items: Mapped[list["ItemRecord"]] = relationship(
        secondary=user_items, back_populates="users", order_by="ItemRecord.id"
    )


class ItemRecord(Base):
    __tablename__ = "items"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(String(2000), default="")
    users: Mapped[list[UserRecord]] = relationship(secondary=user_items, back_populates="items")


class Item(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)


class ItemResponse(Item):
    model_config = ConfigDict(from_attributes=True)
    id: int


class User(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    items: list[Item] = Field(default_factory=list)


class UserResponse(User):
    model_config = ConfigDict(from_attributes=True)
    id: int
    items: list[ItemResponse]


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.scalar(select(UserRecord).limit(1)) is None:
            existing = list(db.scalars(select(ItemRecord).order_by(ItemRecord.id)))
            if not existing:
                existing = [
                    ItemRecord(name="Ноутбук", description="Для учёбы"),
                    ItemRecord(name="Наушники", description="Беспроводные"),
                ]
            db.add(UserRecord(name="Алексей", items=existing))
            db.commit()
    try:
        yield
    finally:
        redis_service.close_redis()


app = FastAPI(title="Items API", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


def get_db():
    with SessionLocal() as db:
        yield db


def find_item(item_id: int, db: Session) -> ItemRecord:
    item = db.get(ItemRecord, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@app.get("/redis/status")
def redis_status():
    return {"connected": redis_service.redis_connected()}


@app.get("/", response_class=HTMLResponse)
def home(request: Request, user_id: int | None = None, db: Session = Depends(get_db)):
    users = list(db.scalars(select(UserRecord).order_by(UserRecord.id)))
    selected = db.get(UserRecord, user_id) if user_id is not None else (users[0] if users else None)
    if user_id is not None and selected is None:
        raise HTTPException(status_code=404, detail="User not found")
    key = redis_service.get_client_key(request.cookies.get("visit_id"))
    increment = redis_service.increment_visits(key)
    count = redis_service.get_visit_count(key) if increment is not None else None
    response = templates.TemplateResponse(
        request=request, name="index.html",
        context={"users": users, "user": selected, "redis_connected": count is not None, "visit_count": count},
    )
    client_id = key.split(":", 1)[1]
    if request.cookies.get("visit_id") != client_id:
        response.set_cookie("visit_id", client_id, max_age=31536000)
    return response


@app.get("/users/", response_model=list[UserResponse])
def list_users(db: Session = Depends(get_db)):
    return db.scalars(select(UserRecord).order_by(UserRecord.id)).all()


@app.post("/users/", response_model=UserResponse, status_code=201)
def create_user(data: User, db: Session = Depends(get_db)):
    user = UserRecord(name=data.name, items=[ItemRecord(**item.model_dump()) for item in data.items])
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/users/{user_id}/items/", response_model=ItemResponse, status_code=201)
def create_user_item(user_id: int, data: Item, db: Session = Depends(get_db)):
    user = db.get(UserRecord, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    item = ItemRecord(**data.model_dump())
    user.items.append(item)
    db.commit()
    db.refresh(item)
    return item


@app.post("/items/", response_model=ItemResponse, status_code=201)
def create_item(data: Item, db: Session = Depends(get_db)):
    item = ItemRecord(**data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.get("/items/", response_model=list[ItemResponse])
def list_items(db: Session = Depends(get_db)):
    return db.scalars(select(ItemRecord).order_by(ItemRecord.id)).all()


@app.get("/items/{item_id}", response_model=ItemResponse)
def read_item(item_id: int, db: Session = Depends(get_db)):
    return find_item(item_id, db)


@app.put("/items/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, data: Item, db: Session = Depends(get_db)):
    item = find_item(item_id, db)
    item.name = data.name
    item.description = data.description
    db.commit()
    db.refresh(item)
    return item


@app.delete("/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = find_item(item_id, db)
    db.delete(item)
    db.commit()
    return {"message": "Item deleted"}


@app.post("/upload/")
async def upload_image(file: UploadFile = File(...)):
    try:
        content = await file.read(5 * 1024 * 1024 + 1)
        if len(content) > 5 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Maximum size is 5 MB")
        if content.startswith(b"\x89PNG\r\n\x1a\n"):
            extension = ".png"
        elif content.startswith(b"\xff\xd8\xff"):
            extension = ".jpg"
        else:
            raise HTTPException(status_code=400, detail="Choose a PNG or JPG image")
        filename = uuid4().hex + extension
        (UPLOAD_DIR / filename).write_bytes(content)
        return {"filename": filename, "message": "Image saved"}
    finally:
        await file.close()
