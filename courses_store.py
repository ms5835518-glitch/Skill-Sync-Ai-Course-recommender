# courses_store.py
from db import get_collection
from datetime import datetime

courses_col = get_collection("courses")

def save_courses(courses: list):
    """
    Accepts list of dicts representing courses.
    Uses upsert by (title, provider) to prevent duplicates.
    """
    for c in courses:
        filter_doc = {"title": c.get("title"), "provider": c.get("provider")}
        update = {"$set": {**c, "updated_at": datetime.utcnow()}}
        courses_col.update_one(filter_doc, update, upsert=True)

def list_courses(limit=50):
    return list(courses_col.find().limit(limit))

def find_by_skill(skill: str, limit=50):
    return list(courses_col.find({"skills": {"$in": [skill.lower(), skill]}}).limit(limit))
