# test_api.py
import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv('AIzaSyC3q7FeJRky3gJ_zMQEUGIsp80MPaM266k')

def test_api():
    print(f"Testing API key: {API_KEY[:10]}...")
    
    url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        'part': 'snippet',
        'q': 'python tutorial',
        'type': 'video',
        'maxResults': 3,
        'key': API_KEY
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print("✅ API key works!")
            print(f"Found {len(data.get('items', []))} videos")
            return True
        else:
            print(f"❌ API error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_api()