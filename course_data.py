# course_data.py
import pandas as pd
from typing import List, Dict, Any
import sys
import os

# Ensure project root is on path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from api_clients.youtube_client import YouTubeCourseAPI
    from config.api_config import APIConfig
    YOUTUBE_AVAILABLE = True
except ImportError as e:
    print(f"Import warning: {e}")
    print("YouTube client not available, using sample data only")
    YOUTUBE_AVAILABLE = False

    # Create mock classes for fallback
    class YouTubeCourseAPI:
        def __init__(self, api_key: str = None):
            self.api_key = api_key
        
        def search_courses(self, search_term: str, max_results: int = 10):
            return []

    class APIConfig:
        YOUTUBE_API_KEY = None
        
        @classmethod
        def is_youtube_configured(cls):
            return False


class CourseData:
    def __init__(self, use_real_data: bool = True):
        self.use_real_data = use_real_data
        self.youtube_client = None

        # Initialize YouTube client if requested and available/configured
        if self.use_real_data and YOUTUBE_AVAILABLE:
            if APIConfig.is_youtube_configured():
                self.youtube_client = YouTubeCourseAPI(APIConfig.YOUTUBE_API_KEY)
                print("✅ YouTube client initialized with API key")
            else:
                print("⚠️ YouTube API key not configured, using sample data")
                self.use_real_data = False
        else:
            if self.use_real_data and not YOUTUBE_AVAILABLE:
                print("⚠️ YouTube client not available. Using sample data.")
                self.use_real_data = False

        # Initialize courses list
        self.courses = self._initialize_courses()

    def _initialize_courses(self) -> pd.DataFrame:
        """Initialize course database with sample or real data."""
        can_use_real_data = (self.use_real_data and self.youtube_client is not None and YOUTUBE_AVAILABLE)

        if can_use_real_data:
            try:
                print("🔄 Attempting to load real courses from YouTube...")
                df = self._get_real_courses()
                # If we got at least one real course, return those only (avoid sample duplication)
                if not df.empty:
                    return df
                else:
                    print("⚠️ No real YouTube courses found — falling back to sample data.")
                    return self._get_sample_courses()
            except Exception as e:
                print(f"❌ Error loading real courses: {e}")
                print("🔄 Falling back to sample courses...")
                return self._get_sample_courses()
        else:
            print("📚 Using sample course database...")
            return self._get_sample_courses()

    def _get_sample_courses(self) -> pd.DataFrame:
        """Fallback sample courses with varied, real-looking YouTube links and thumbnails."""
        # Hand-picked real public tutorial video IDs (diverse topics)
        sample_videos = [
            ("rfscVS0vtbw", "FreeCodeCamp"),     # Python
            ("7eh4d6sabA0", "Programming with Mosh"),  # ML
            ("JJmcL1N2KQs", "freeCodeCamp"),   # JavaScript
            ("zFZrkCIc2Oc", "freeCodeCamp"),   # React
            ("WLQDpY7l3g0", "Traversy Media"), # Web Dev
            ("IX2b3hxBU8k", "freeCodeCamp"),   # Data Science
            ("HXV3zeQKqGY", "freeCodeCamp"),   # SQL
            ("8mAITcNt710", "Bro Code"),       # Python alt
        ]

        courses_data = [
            {
                'id': 1,
                'title': 'Python for Beginners - Full Course',
                'skills': ['python', 'programming', 'algorithms'],
                'level': 'beginner',
                'duration': '6h 30m',
                'provider': 'YouTube',
                'rating': 4.7,
                'price': 0.0,
                'source': 'sample',
                'channel': 'FreeCodeCamp',
                'views': '2.1M',
                'url': f'https://www.youtube.com/watch?v={sample_videos[0][0]}',
                'thumbnail': f'https://img.youtube.com/vi/{sample_videos[0][0]}/hqdefault.jpg',
                'published_at': '2023-10-15'
            },
            {
                'id': 2,
                'title': 'Machine Learning Fundamentals Tutorial',
                'skills': ['python', 'machine learning', 'statistics', 'data analysis'],
                'level': 'intermediate',
                'duration': '4h 15m',
                'provider': 'YouTube',
                'rating': 4.8,
                'price': 0.0,
                'source': 'sample',
                'channel': 'Programming with Mosh',
                'views': '1.5M',
                'url': f'https://www.youtube.com/watch?v={sample_videos[1][0]}',
                'thumbnail': f'https://img.youtube.com/vi/{sample_videos[1][0]}/hqdefault.jpg',
                'published_at': '2024-01-10'
            },
            {
                'id': 3,
                'title': 'JavaScript for Web Developers - Full Course',
                'skills': ['javascript', 'web development', 'frontend', 'dom'],
                'level': 'beginner',
                'duration': '7h 10m',
                'provider': 'YouTube',
                'rating': 4.5,
                'price': 0.0,
                'source': 'sample',
                'channel': 'freeCodeCamp',
                'views': '1.8M',
                'url': f'https://www.youtube.com/watch?v={sample_videos[2][0]}',
                'thumbnail': f'https://img.youtube.com/vi/{sample_videos[2][0]}/hqdefault.jpg',
                'published_at': '2023-12-01'
            },
            {
                'id': 4,
                'title': 'React JS Course for Beginners',
                'skills': ['javascript', 'react', 'frontend', 'web development'],
                'level': 'beginner',
                'duration': '5h 20m',
                'provider': 'YouTube',
                'rating': 4.6,
                'price': 0.0,
                'source': 'sample',
                'channel': 'freeCodeCamp',
                'views': '1.3M',
                'url': f'https://www.youtube.com/watch?v={sample_videos[3][0]}',
                'thumbnail': f'https://img.youtube.com/vi/{sample_videos[3][0]}/hqdefault.jpg',
                'published_at': '2023-08-15'
            },
            {
                'id': 5,
                'title': 'Web Development with Django - Complete Guide',
                'skills': ['python', 'django', 'web development', 'html', 'css'],
                'level': 'intermediate',
                'duration': '5h 45m',
                'provider': 'YouTube',
                'rating': 4.6,
                'price': 0.0,
                'source': 'sample',
                'channel': 'Traversy Media',
                'views': '890K',
                'url': f'https://www.youtube.com/watch?v={sample_videos[4][0]}',
                'thumbnail': f'https://img.youtube.com/vi/{sample_videos[4][0]}/hqdefault.jpg',
                'published_at': '2023-11-20'
            }
        ]

        df = pd.DataFrame(courses_data)
        return df

    def _get_real_courses(self) -> pd.DataFrame:
        """Get real courses from YouTube API with error handling."""
        all_courses: List[Dict[str, Any]] = []

        try:
            if not self.youtube_client:
                print("❌ YouTube client not available for real data fetch")
                return pd.DataFrame()

            print("🎬 Fetching real courses from YouTube...")

            # Use a set of general search terms; these can be replaced by user's target skills
            search_terms = ['python programming', 'web development', 'data science', 'machine learning']

            for term in search_terms:
                print(f"   Searching for: {term}")
                youtube_courses = self.youtube_client.search_courses(term, max_results=3)

                if youtube_courses:
                    for course in youtube_courses:
                        # normalize and guarantee required fields
                        course = dict(course)  # shallow copy
                        course['source'] = 'youtube_api'
                        course['price'] = course.get('price', 0.0)
                        course['provider'] = course.get('platform', 'YouTube')
                        course['id'] = len(all_courses) + 1
                        # ensure url & thumbnail exist
                        course['url'] = str(course.get('url') or '').strip()
                        course['thumbnail'] = str(course.get('thumbnail') or '')
                        all_courses.append(course)

                    print(f"   ✅ Found {len(youtube_courses)} courses for '{term}'")
                else:
                    print(f"   ❌ No courses found for '{term}'")

            print(f"📚 Total YouTube courses loaded: {len(all_courses)}")
        except Exception as e:
            print(f"❌ YouTube API error: {e}")

        # If zero real courses found, return empty DataFrame (caller will fallback to sample)
        if len(all_courses) == 0:
            return pd.DataFrame()

        # Deduplicate by title (keep first occurrence)
        seen_titles = set()
        unique_courses = []
        for c in all_courses:
            title = (c.get('title') or '').strip()
            if not title:
                continue
            if title in seen_titles:
                continue
            seen_titles.add(title)
            unique_courses.append(c)

        df = pd.DataFrame(unique_courses)
        return df

    def refresh_courses(self, target_skills: List[str] = None) -> None:
        """Refresh course data with real YouTube API calls. Uses target_skills if provided.
        FIXED: Corrected indentation and increased max_results for diversity."""
        if not target_skills:
            target_skills = ['python', 'programming', 'data science']

        can_refresh = (self.youtube_client is not None and YOUTUBE_AVAILABLE)
        if not can_refresh:
            print("⚠️ Cannot refresh - YouTube client not available")
            return

        all_courses: List[Dict[str, Any]] = []
        print("🔄 Refreshing courses with YouTube API...")

        # Use each target skill as a search term to get relevant videos
        for skill in target_skills:
            term = f"{skill} full course tutorial"
            print(f"   Searching for: {term}")
            try:
                # MODIFICATION APPLIED: Increased max_results from 5 to 10 for better variety
                youtube_courses = self.youtube_client.search_courses(skill, max_results=10)
                
                if youtube_courses:
                    for course in youtube_courses:
                        course = dict(course)
                        course['source'] = 'youtube_api'
                        course['price'] = course.get('price', 0.0)
                        course['provider'] = course.get('platform', 'YouTube')
                        course['id'] = len(all_courses) + 1
                        course['url'] = str(course.get('url') or '').strip()
                        course['thumbnail'] = str(course.get('thumbnail') or '')
                        all_courses.append(course)
                    print(f"   ✅ Found {len(youtube_courses)} courses for {skill}")
                else:
                    print(f"   ❌ No courses found for {skill}")
            except Exception as e:
                print(f"   ❌ YouTube API error for {skill}: {e}")

        # Remove duplicates based on title
        seen_titles = set()
        unique_courses = []
        for course in all_courses:
            title = (course.get('title') or '').strip()
            if not title:
                continue
            if title in seen_titles:
                continue
            seen_titles.add(title)
            unique_courses.append(course)

        if unique_courses:
            self.courses = pd.DataFrame(unique_courses)
            print(f"✅ Refreshed course database with {len(unique_courses)} YouTube courses")
        else:
            print("⚠️ No new courses found, keeping existing data")

    def get_all_courses(self) -> pd.DataFrame:
        """Return all courses"""
        return self.courses

    def get_courses_by_skill(self, skill: str) -> pd.DataFrame:
        """Get courses that teach a specific skill"""
        if getattr(self, 'courses', None) is None or self.courses.empty:
            return pd.DataFrame()

        return self.courses[
            self.courses['skills'].apply(
                lambda skills: skill.lower() in [s.lower() for s in skills]
                if isinstance(skills, list) else False
            )
        ]

    def get_courses_by_level(self, level: str) -> pd.DataFrame:
        """Get courses by difficulty level"""
        if getattr(self, 'courses', None) is None or self.courses.empty:
            return pd.DataFrame()
        return self.courses[self.courses['level'].str.lower() == level.lower()]

    def get_free_courses(self) -> pd.DataFrame:
        """Get all free courses (all YouTube courses are free)"""
        if getattr(self, 'courses', None) is None or self.courses.empty:
            return pd.DataFrame()
        return self.courses[self.courses['price'] == 0.0]

    def get_courses_by_provider(self, provider: str = 'YouTube') -> pd.DataFrame:
        """Get courses by provider"""
        if getattr(self, 'courses', None) is None or self.courses.empty:
            return pd.DataFrame()
        return self.courses[self.courses['provider'].str.lower() == provider.lower()]

    def search_courses(self, query: str) -> pd.DataFrame:
        """Search courses by title, skills, or description"""
        if getattr(self, 'courses', None) is None or self.courses.empty:
            return pd.DataFrame()

        query = query.lower()
        mask = (
            self.courses['title'].str.lower().str.contains(query, na=False) |
            self.courses['skills'].apply(
                lambda skills: any(query in str(s).lower() for s in skills)
                if isinstance(skills, list) else False
            ) |
            self.courses.get('channel', '').str.lower().str.contains(query, na=False)
        )
        return self.courses[mask]

    def add_course(self, course_data: Dict[str, Any]) -> None:
        """Add a new course to the database"""
        new_course = pd.DataFrame([course_data])
        if getattr(self, 'courses', None) is None or self.courses.empty:
            self.courses = new_course
        else:
            self.courses = pd.concat([self.courses, new_course], ignore_index=True)

    def get_top_rated_courses(self, n: int = 10) -> pd.DataFrame:
        """Get top rated courses"""
        if getattr(self, 'courses', None) is None or self.courses.empty:
            return pd.DataFrame()
        return self.courses.nlargest(n, 'rating')

    def get_recent_courses(self, n: int = 10) -> pd.DataFrame:
        """Get most recently published courses"""
        if getattr(self, 'courses', None) is None or self.courses.empty:
            return pd.DataFrame()
        if 'published_at' in self.courses.columns:
            return self.courses.nlargest(n, 'published_at')
        return self.courses.head(n)