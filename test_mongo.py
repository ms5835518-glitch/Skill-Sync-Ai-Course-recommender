# test_mongo.py
import os
from dotenv import load_dotenv
from pymongo import MongoClient
import certifi

load_dotenv()

uri = os.getenv("MONGODB_URI")
dbname = os.getenv("MONGODB_DBNAME")

print("Loaded URI:", uri)

try:
    client = MongoClient(
        uri,
        tls=True,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=10000
    )
    print("Databases:", client.list_database_names())
    print("✅ Connection successful!")
except Exception as e:
    print("❌ Connection failed:")
    print(e)
