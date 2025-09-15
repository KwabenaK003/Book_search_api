def replace_book_id(book):
    book["id"] = str(book["_id"])
    del book["_id"]
    return book