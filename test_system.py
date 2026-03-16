# test_system.py
try:
    from course_data import CourseData
    from user_profile import UserProfile
    from skills_assessment import SkillsAssessment
    from recommendation_engine import RecommendationEngine
    
    print("✓ All modules imported successfully!")
    
    # Test basic functionality
    course_data = CourseData()
    print(f"✓ Course data loaded: {len(course_data.get_all_courses())} courses")
    
    skills_assessor = SkillsAssessment()
    print(f"✓ Skills assessment initialized: {len(skills_assessor.get_available_roles())} roles available")
    
    # Test user profile
    user = UserProfile(
        name="Test User",
        current_skills=["python"],
        target_skills=["machine learning"],
        experience_level="beginner",
        preferred_duration=40,
        max_budget=50.0,
        learning_goals="Learn AI"
    )
    print("✓ User profile created successfully")
    
    # Test recommendation engine
    engine = RecommendationEngine(course_data)
    recommendations = engine.recommend_courses(user, top_n=2)
    print(f"✓ Recommendation engine working: {len(recommendations)} recommendations generated")
    
    print("\n🎉 All systems working correctly! You can run main.py now.")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print("Please check that all files are in the same directory.")