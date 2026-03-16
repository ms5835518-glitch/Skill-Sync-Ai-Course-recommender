# user_store.py
from db import get_collection
from datetime import datetime
from bson import ObjectId

users_col = get_collection("users")

def create_user(email: str, password_hash: str, full_name: str = None):
    # store minimal profile; in real apps, store hashed password only
    now = datetime.utcnow()
    user_doc = {
        "email": email,
        "password_hash": password_hash,  # hash in production
        "full_name": full_name,
        "created_at": now,
        "last_login": None,
        "profile": {}
    }
    res = users_col.insert_one(user_doc)
    return str(res.inserted_id)

def get_user_by_email(email: str):
    return users_col.find_one({"email": email})

def set_last_login(email: str):
    users_col.update_one({"email": email}, {"$set": {"last_login": datetime.utcnow()}})

def update_profile(email: str, profile: dict):
    users_col.update_one({"email": email}, {"$set": {"profile": profile}})
