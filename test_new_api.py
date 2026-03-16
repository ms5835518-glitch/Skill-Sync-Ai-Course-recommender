# test_new_api.py
import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv('YOUTUBE_API_KEY')

def test_api():
    print(f"Testing NEW API key: {API_KEY}")
    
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
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            print(f"✅ SUCCESS! Found {len(items)} videos")
            for item in items:
                title = item['snippet']['title']
                print(f"  📹 {title}")
            return True
        else:
            print(f"❌ FAILED: {response.status_code}")
            print(f"Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_api()