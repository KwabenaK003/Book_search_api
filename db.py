from pymongo import MongoClient
import os
from dotenv import load_dotenv


load_dotenv()

#Connect to Mongo Atlas Cluster
mongo_client = MongoClient(os.getenv("MONGO_URI"))


# Access database
books_app_db = mongo_client["books_app_db"]


# Pick a connection to operate on
reading_list = books_app_db["books"]
