from fastapi import FastAPI, HTTPException
import os
from dotenv import load_dotenv
import requests
from db import reading_list
from bson.objectid import ObjectId
from pydantic import BaseModel
from typing import List, Optional
# from utils import replace_book_id



load_dotenv()

app = FastAPI(title="Book Search API")

api_key = os.getenv("GOOGLE_BOOKS_API_KEY")
base_url = os.getenv("BASE_URL")


class BookStatus(BaseModel):
    title: str
    authors: List[str]
    published_date: Optional[str] = None
    user_status: str # "reading", "finished"

@app.get("/")
def get_home():
    return {"message":"Welcome to KKBs Book Search API"}

@app.get("/books/{title}", summary= "Search books")
def search_books(title:str, author: str):
    # get_books = reading_list.find(
    #     filter={
    #         "$or": [
    #             {"title": {"$regex": title, "$options": "i"}},
    #             {"authors": {"$regex": author, "$options": "i"}},
    #         ]
    #     }).to_list()
    # return {"books": list(map(replace_book_id, get_books))}
    

    url = f"{base_url}?q=intitle:{title}&key={api_key}"
    response = requests.get(url)

    if not ObjectId.is_valid(title):
        raise HTTPException(status_code=500, detail="Google Books API request failed.")
    
    data = response.json()
    books = []

    for item in data.get("items, []"):
        volume = item["volumeInfo"]
        books.append({
            "title" : volume.get("title"),
            "authors" : volume.get("authors", []),
            "published_date" : volume.get("publishedDate")
        })
    return {"results": books}


@app.post("/reading-list", summary= "Save book and Status")
def book_reading_list(book: BookStatus):
    reading_list.insert_one(book.dict())
    return {"message": "Book added to the reading list"}

@app.get("/reading-list", summary= "Show reading list")
def get_reading_list():
    books = list(reading_list.find({}, {"_id": 0}))
    return {"reading list": books}


@app.get("/recommendations/{author}", summary= "Add recommendations")
def get_recommendations(author: str):
    url = f"{base_url}?q=inauthor{author}&key={api_key}"
    response = requests.get(url)

    data = response.json()
    recommended = []

    if not ObjectId.is_valid(author):
        raise HTTPException(status_code=500, detail="Google Books API request failed.")
    
    for item in data.get("items, []"):
        volume = item["volumeInfo"]
        recommended.append({
            "title" : volume.get("title"),
            "authors" : volume.get("authors", []),
            "published_date" : volume.get("publishedDate")
        })
    return {"recommendations": recommended}