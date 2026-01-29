from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
from typing import List, Optional
import shutil
import os

app = FastAPI(title="Mini Library API")

#SECURITY
security = HTTPBasic()

def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    if credentials.username != "admin" or credentials.password != "admin123":
        raise HTTPException(status_code=401, detail="Unauthorized")
    return True

#DATA MODEL
class Book(BaseModel):
    id: int
    title: str
    author: str
    year: int

#IN-MEMORY DATABASE
books_db = []

# ENSURE COVER FOLDER 
if not os.path.exists("covers"):
    os.makedirs("covers")

#ROUTES

# GET all books (optional filter by author)
@app.get("/books", response_model=List[Book])
def get_books(author: Optional[str] = None):
    if author:
        filtered_books = []
        for book in books_db:
            if book.author.lower() == author.lower():
                filtered_books.append(book)
        return filtered_books
    return books_db


# GET book by ID
@app.get("/books/{book_id}", response_model=Book)
def get_book(book_id: int):
    for book in books_db:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")


# CREATE new book
@app.post("/books", status_code=201)
def create_book(book: Book):
    for b in books_db:
        if b.id == book.id:
            raise HTTPException(status_code=400, detail="Book ID already exists")

    books_db.append(book)
    return {"message": "Book created successfully"}


# UPDATE book
@app.put("/books/{book_id}")
def update_book(book_id: int, updated_book: Book):
    for book in books_db:
        if book.id == book_id:
            book.title = updated_book.title
            book.author = updated_book.author
            book.year = updated_book.year
            return {"message": "Book updated successfully"}

    raise HTTPException(status_code=404, detail="Book not found")


# DELETE book (admin only)
@app.delete("/books/{book_id}")
def delete_book(book_id: int, auth: bool = Depends(authenticate)):
    for i in range(len(books_db)):
        if books_db[i].id == book_id:
            books_db.pop(i)
            return {"message": "Book deleted successfully"}

    raise HTTPException(status_code=404, detail="Book not found")


# UPLOAD cover image
@app.post("/books/{book_id}/cover")
def upload_cover(book_id: int, file: UploadFile = File(...)):
    for book in books_db:
        if book.id == book_id:
            file_path = f"covers/{book_id}_{file.filename}"

            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            return {
                "message": "Cover uploaded successfully",
                "file_path": file_path
            }

    raise HTTPException(status_code=404, detail="Book not found")
