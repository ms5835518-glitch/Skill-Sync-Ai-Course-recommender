# db.py
import os
from pymongo import MongoClient, ASCENDING
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DBNAME = os.getenv("MONGODB_DBNAME", "skillsync")

if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI not set in environment")

_client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
_db = _client[MONGODB_DBNAME]

def get_db():
    """Return the MongoDB database object."""
    return _db

def get_collection(name):
    return _db[name]

# Optional helper to create useful indexes once
def ensure_indexes():
    users = get_collection("users")
    users.create_index([("email", ASCENDING)], unique=True)
    courses = get_collection("courses")
    courses.create_index([("title", ASCENDING)])
    courses.create_index([("source", ASCENDING)])
    # any other indexes you need...
