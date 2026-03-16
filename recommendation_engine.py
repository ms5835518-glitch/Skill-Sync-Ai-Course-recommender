import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler
from typing import List, Dict, Any, Optional
import re

class RecommendationEngine:
    def __init__(self, course_data):
        self.course_data = course_data
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
        self.scaler = MinMaxScaler()
    
    def _parse_duration_to_hours(self, duration_value) -> float:
        """
        Parse various duration formats into numeric hours.
        """
        try:
            if pd.isna(duration_value):
                return 0.0
            if isinstance(duration_value, (int, float, np.integer, np.floating)):
                return float(duration_value)
            s = str(duration_value).strip().lower()
            if re.fullmatch(r'^\d+(\.\d+)?$', s):
                return float(s)
            hours = 0
            minutes = 0
            m = re.search(r'(\d+)\s*h', s)
            if m:
                hours = int(m.group(1))
            m2 = re.search(r'(\d+)\s*m', s)
            if m2:
                minutes = int(m2.group(1))
            if hours == 0 and minutes == 0:
                if ':' in s:
                    parts = s.split(':')
                    try:
                        h = int(parts[0])
                        m = int(parts[1]) if len(parts) > 1 else 0
                        return h + m/60.0
                    except:
                        return 0.0
                try:
                    return float(s)
                except:
                    return 0.0
            return float(hours) + float(minutes)/60.0
        except Exception:
            return 0.0

    def _prepare_course_features(self) -> pd.DataFrame:
        """Prepare course features for recommendation (FIXED: ensures robust data prep)"""
        try:
            courses = self.course_data.get_all_courses()
            if courses is None or courses.empty:
                return pd.DataFrame()
            courses = courses.copy()

            expected_cols = {
                'id': None, 'title': 'Untitled', 'skills': [], 'level': 'unknown',
                'duration': 0, 'price': 0.0, 'rating': 0.0, 'provider': 'Unknown',
                'url': '', 'thumbnail': '', 'source': 'sample'
            }
            for col, default in expected_cols.items():
                if col not in courses.columns:
                    courses[col] = default

            courses['skills'] = courses['skills'].apply(lambda x: x if isinstance(x, list) else [])
            
            def safe_join_skills(skill_list):
                if isinstance(skill_list, list):
                    return ' '.join(str(s).lower() for s in skill_list if s)
                return ''
                
            courses['skills_str'] = courses['skills'].apply(safe_join_skills)

            courses['duration_hours'] = courses['duration'].apply(self._parse_duration_to_hours)

            numeric_columns = ['duration_hours', 'price', 'rating']
            for col in numeric_columns:
                courses[col] = pd.to_numeric(courses[col], errors='coerce')
                median_val = courses[col].median()
                if np.isnan(median_val):
                    median_val = 0.0
                courses[col] = courses[col].fillna(median_val)

            courses['url'] = courses['url'].fillna('').astype(str)
            courses['thumbnail'] = courses['thumbnail'].fillna('').astype(str)
            courses['title'] = courses['title'].fillna('Untitled').astype(str)
            courses['level'] = courses['level'].fillna('unknown').astype(str)

            return courses

        except Exception as e:
            print(f"Error preparing course features: {e}")
            return pd.DataFrame()

    def _calculate_similarity_scores(self, user_profile, courses: pd.DataFrame) -> pd.Series:
        """Calculate similarity scores between user needs and courses (FIXED: Standardized skill input)"""
        try:
            if courses.empty:
                return pd.Series(dtype=float)

            raw_target_skills = getattr(user_profile, 'target_skills', [])
            
            # CRITICAL FIX: Standardize user target skills (e.g., 'data_scientist' -> 'data scientist')
            standardized_target_skills = [s.lower().replace('_', ' ') for s in raw_target_skills]
            
            user_skills_text = ' '.join(standardized_target_skills)
            
            skills_corpus = list(courses['skills_str'])
            skills_corpus.append(user_skills_text)

            tfidf_matrix = self.vectorizer.fit_transform(skills_corpus)

            user_vector = tfidf_matrix[-1]
            course_vectors = tfidf_matrix[:-1]

            skill_similarity = cosine_similarity(user_vector, course_vectors).flatten()

            return pd.Series(skill_similarity, index=courses.index, dtype=float)

        except Exception as e:
            print(f"Error calculating similarity scores: {e}")
            try:
                return pd.Series([0.0] * len(courses), index=courses.index, dtype=float)
            except:
                return pd.Series(dtype=float)

    def _calculate_preference_scores(self, user_profile, courses: pd.DataFrame) -> pd.Series:
        """Calculate scores based on user preferences"""
        try:
            if courses.empty:
                return pd.Series(dtype=float)

            scores = []

            for _, course in courses.iterrows():
                score = 0.0
                level_score = self._calculate_level_score(getattr(user_profile, 'experience_level', 'beginner'), course.get('level', 'unknown'))
                score += level_score * 0.4
                preferred = getattr(user_profile, 'preferred_duration', 0)
                duration_score = self._calculate_duration_score(preferred, course.get('duration_hours', 0))
                score += duration_score * 0.2
                budget_score = self._calculate_budget_score(getattr(user_profile, 'max_budget', 0.0), course.get('price', 0.0))
                score += budget_score * 0.2
                rating_score = self._calculate_rating_score(course.get('rating', 0.0))
                score += rating_score * 0.2
                scores.append(score)

            return pd.Series(scores, index=courses.index, dtype=float)

        except Exception as e:
            print(f"Error calculating preference scores: {e}")
            try:
                return pd.Series([0.0] * len(courses), index=courses.index, dtype=float)
            except:
                return pd.Series(dtype=float)

    def _calculate_level_score(self, user_level: str, course_level: str) -> float:
        """Calculate score for level matching"""
        level_hierarchy = {'beginner': 0, 'intermediate': 1, 'advanced': 2}
        try:
            user_level_idx = level_hierarchy.get(str(user_level).lower(), 0)
            course_level_idx = level_hierarchy.get(str(course_level).lower(), 0)

            if user_level_idx == course_level_idx:
                return 1.0
            elif abs(user_level_idx - course_level_idx) == 1:
                return 0.7
            else:
                return 0.3
        except:
            return 0.5 

    def _calculate_duration_score(self, preferred_duration: int, course_duration_hours: float) -> float:
        """Calculate score for duration preference (preferred_duration in hours)"""
        try:
            if not preferred_duration or preferred_duration <= 0:
                return 0.5

            duration_ratio = float(course_duration_hours) / float(preferred_duration) if preferred_duration else 1.0

            if duration_ratio <= 1.0:
                return 1.0
            elif duration_ratio <= 1.5:
                return 0.8
            elif duration_ratio <= 2.0:
                return 0.5
            else:
                return 0.2
        except:
            return 0.5

    def _calculate_budget_score(self, max_budget: float, course_price: float) -> float:
        """Calculate score for budget constraint"""
        try:
            if not max_budget or max_budget <= 0:
                return 0.5

            price_ratio = float(course_price) / float(max_budget) if max_budget else 1.0

            if price_ratio <= 0.5:
                return 1.0
            elif price_ratio <= 1.0:
                return 0.9
            elif price_ratio <= 1.2:
                return 0.6
            elif price_ratio <= 1.5:
                return 0.3
            else:
                return 0.1
        except:
            return 0.5

    def _calculate_rating_score(self, course_rating: float) -> float:
        """Calculate score based on course rating"""
        try:
            return min(float(course_rating) / 5.0, 1.0)
        except:
            return 0.5

    def recommend_courses(self, user_profile, top_n: int = 5) -> pd.DataFrame:
        """Generate course recommendations for user (RESTORED: Full logic now running)"""
        try:
            courses = self._prepare_course_features() 

            if courses.empty:
                print("RECO ENGINE DEBUG: No courses available for recommendation (empty DataFrame)")
                return pd.DataFrame()

            similarity_scores = self._calculate_similarity_scores(user_profile, courses)
            preference_scores = self._calculate_preference_scores(user_profile, courses)

            if similarity_scores.empty:
                similarity_scores = pd.Series([0.0] * len(courses), index=courses.index)
            if preference_scores.empty:
                preference_scores = pd.Series([0.0] * len(courses), index=courses.index)

            total_scores = similarity_scores * 0.6 + preference_scores * 0.4

            courses = courses.copy()
            courses['similarity_score'] = similarity_scores
            courses['preference_score'] = preference_scores
            courses['recommendation_score'] = total_scores

            # Filter out courses with very low similarity
            min_similarity_threshold = 0.05
            
            filtered_courses = courses[courses['similarity_score'] >= min_similarity_threshold]

            if filtered_courses.empty:
                print("RECO ENGINE DEBUG: No courses meet the minimum similarity threshold (0.05). All courses filtered out.")
                return pd.DataFrame()
            
            recommended_courses = filtered_courses.nlargest(top_n, 'recommendation_score')

            output_columns = [
                'id', 'title', 'skills', 'level', 'duration', 'duration_hours',
                'price', 'rating', 'provider', 'url', 'thumbnail',
                'recommendation_score', 'similarity_score', 'preference_score'
            ]
            available_columns = [col for col in output_columns if col in recommended_courses.columns]

            df_out = recommended_courses[available_columns].copy()
            for c in ['recommendation_score', 'similarity_score', 'preference_score', 'rating', 'price', 'duration_hours']:
                if c in df_out.columns:
                    df_out[c] = pd.to_numeric(df_out[c], errors='coerce').round(3)

            if 'url' in df_out.columns:
                df_out['url'] = df_out['url'].fillna('').astype(str)

            return df_out

        except Exception as e:
            print(f"Error generating recommendations: {e}")
            return pd.DataFrame()

    def explain_recommendation(self, course_id: int, user_profile) -> Dict[str, Any]:
        """Provide explanation for why a course was recommended (FIXED: Added standardization logic)"""
        try:
            courses = self._prepare_course_features() 
            
            if courses.empty:
                return {'error': 'No courses available'}

            # Use loc for reliable index lookup if 'id' is in the index, or filter directly
            course_match = courses[courses['id'] == course_id]
            
            if course_match.empty:
                # If course_id is not found in the 'id' column, check the index (default pandas index)
                try:
                    course = courses.loc[course_id]
                except KeyError:
                    return {'error': f'Course with ID {course_id} not found'}
            else:
                course = course_match.iloc[0]

            # Calculate individual scores for explanation
            level_score = self._calculate_level_score(getattr(user_profile, 'experience_level', 'beginner'), course.get('level', 'unknown'))
            duration_score = self._calculate_duration_score(getattr(user_profile, 'preferred_duration', 0), course.get('duration_hours', 0))
            budget_score = self._calculate_budget_score(getattr(user_profile, 'max_budget', 0.0), course.get('price', 0.0))
            rating_score = self._calculate_rating_score(course.get('rating', 0.0))

            # Find matched skills (using the standardized logic for robust comparison)
            matched_skills = []
            if getattr(user_profile, 'target_skills', None) and 'skills' in course:
                course_skills_lower = [str(s).lower().replace('_', ' ') for s in course['skills']]
                user_targets_standardized = [s.lower().replace('_', ' ') for s in user_profile.target_skills]
                
                # Match standardized targets against standardized course skills
                # Keep original target names for display (e.g., Python, Data Science)
                matched_skills = [
                    target for target in user_profile.target_skills
                    if target.lower().replace('_', ' ') in course_skills_lower
                ]


            explanation = {
                'course_title': course.get('title', 'Unknown'),
                'course_level': course.get('level', 'Unknown'),
                'user_level': getattr(user_profile, 'experience_level', 'Unknown'),
                'matched_skills': matched_skills,
                'total_matched_skills': len(matched_skills),
                'level_suitable': level_score >= 0.7,
                'level_score': round(level_score, 3),
                'within_budget': budget_score >= 0.6,
                'budget_score': round(budget_score, 3),
                'duration_appropriate': duration_score >= 0.5,
                'duration_score': round(duration_score, 3),
                'high_rating': rating_score >= 0.8,
                'rating_score': round(rating_score, 3),
                'course_duration_hours': course.get('duration_hours', 0),
                'user_preferred_duration': getattr(user_profile, 'preferred_duration', 0),
                'course_price': course.get('price', 0),
                'user_max_budget': getattr(user_profile, 'max_budget', 0),
                'course_rating': course.get('rating', 0)
            }

            # Generate recommendation reasons
            reasons = []
            if len(matched_skills) > 0:
                reasons.append(f"Teaches {len(matched_skills)} of your target skills: {', '.join(matched_skills[:3])}")
            if level_score >= 0.7:
                reasons.append("Matches your experience level perfectly")
            elif level_score >= 0.5:
                reasons.append("Appropriate for your skill level")
            if budget_score >= 0.9:
                reasons.append("Well within your budget")
            elif budget_score >= 0.6:
                reasons.append("Fits your budget")
            if duration_score >= 0.8:
                reasons.append("Perfect duration for your schedule")
            elif duration_score >= 0.5:
                reasons.append("Reasonable duration")
            if rating_score >= 0.9:
                reasons.append("Excellent ratings from other learners")
            elif rating_score >= 0.8:
                reasons.append("Highly rated by learners")

            explanation['reasons'] = reasons
            explanation['overall_suitability'] = "Excellent" if len(reasons) >= 4 else "Good" if len(reasons) >= 2 else "Fair"

            return explanation

        except Exception as e:
            # This is the error you were seeing: the function was missing/misindented
            return {'error': f'Error generating explanation: {str(e)}'}

    def get_recommendation_breakdown(self, user_profile, top_n: int = 3) -> Dict[str, Any]:
        """Get detailed breakdown of recommendations"""
        try:
            recommendations = self.recommend_courses(user_profile, top_n)

            if recommendations.empty:
                return {'error': 'No recommendations available'}

            breakdown = {
                'user_profile': {
                    'target_skills': getattr(user_profile, 'target_skills', []),
                    'experience_level': getattr(user_profile, 'experience_level', ''),
                    'preferred_duration': getattr(user_profile, 'preferred_duration', 0),
                    'max_budget': getattr(user_profile, 'max_budget', 0)
                },
                'total_courses_considered': len(self._prepare_course_features()),
                'recommendations': []
            }

            for _, course in recommendations.iterrows():
                # Use the fixed explain_recommendation function
                explanation = self.explain_recommendation(course['id'], user_profile)
                course_info = {
                    'id': course['id'],
                    'title': course['title'],
                    'recommendation_score': float(course['recommendation_score']) if 'recommendation_score' in course else 0.0,
                    'similarity_score': float(course.get('similarity_score', 0)),
                    'preference_score': float(course.get('preference_score', 0)),
                    'explanation': explanation,
                    'url': course.get('url', '')
                }
                breakdown['recommendations'].append(course_info)

            return breakdown

        except Exception as e:
            return {'error': f'Error generating breakdown: {str(e)}'}

# Example usage and testing block (remains the same)
if __name__ == "__main__":
    # Mock classes for testing
    class MockCourseData:
        def get_all_courses(self):
            return pd.DataFrame({
                'id': [1, 2, 3],
                'title': ['Python Course', 'ML Course', 'Web Dev Course'],
                'skills': [['python', 'programming'], ['machine learning', 'python'], ['javascript', 'html']],
                'level': ['beginner', 'intermediate', 'beginner'],
                'duration': [40, '5h 0m', '30'], 
                'price': [49.99, 79.99, 39.99],
                'rating': [4.7, 4.8, 4.5],
                'provider': ['Coursera', 'edX', 'Udemy'],
                'url': [
                    'https://www.youtube.com/watch?v=rfscVS0vtbw',
                    'https://www.youtube.com/watch?v=7eh4d6sabA0',
                    'https://www.youtube.com/watch?v=JJmcL1N2KQs'
                ]
            })

    class MockUserProfile:
        def __init__(self):
            self.target_skills = ['python', 'machine learning']
            self.experience_level = 'beginner'
            self.preferred_duration = 50
            self.max_budget = 70.0

    # Test the recommendation engine
    course_data = MockCourseData()
    engine = RecommendationEngine(course_data)
    user_profile = MockUserProfile()

    print("Testing Recommendation Engine:")
    recommendations = engine.recommend_courses(user_profile)
    print("\nRecommended Courses:")
    print(recommendations)

    if not recommendations.empty:
        course_id = recommendations.iloc[0]['id']
        explanation = engine.explain_recommendation(course_id, user_profile)
        print(f"\nExplanation for top recommendation:")
        for key, value in explanation.items():
            print(f"{key}: {value}")