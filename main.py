import json
import os
from fastapi import FastAPI,HTTPException
from mangum import Mangum
from typing import Literal,Optional
from uuid import uuid4
import random
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel


class Book(BaseModel):
    name: str
    genre: Literal['Fiction', 'Non-Fiction', 'Science Fiction', 'Fantasy', 'Mystery']
    price: float
    book_id: Optional[str] = uuid4().hex

BOOKS_FILE = 'books.json'
BOOKS=[]

if os.path.exists(BOOKS_FILE):
    with open(BOOKS_FILE, 'r') as f:
        BOOKS = json.load(f)

app = FastAPI()
handler = Mangum(app)

@app.get("/")
async def root():
    return {"message": "Welcome to the Book APP!"}

@app.post("/random_book")
async def random_book():
    return random.choice(BOOKS)

@app.post("/list_books")
async def list_books():
    return {"books": BOOKS}

@app.post("/book_by_index/{index}")
async def book_by_index(index: int):
    if index < 0 or index >= len(BOOKS):
        raise HTTPException(status_code=404, detail="Book not found")
    return {"book": BOOKS[index]}

@app.post("/add_book")
async def add_book(book: Book):
    book.book_id = uuid4().hex
    book_dict = jsonable_encoder(book)
    BOOKS.append(book_dict)
    
    with open(BOOKS_FILE, 'w') as f:
        json.dump(BOOKS, f, indent=4)

    return {"message": "Book added successfully", "book": book_dict}

@app.post("/get_book")
async def get_book(book_id: str):
    for book in BOOKS:
        if book["book_id"] == book_id:
            return {"book": book}
    raise HTTPException(status_code=404, detail="Book not found")
