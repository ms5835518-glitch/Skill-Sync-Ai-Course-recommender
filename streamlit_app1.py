import streamlit as st
import pandas as pd
from course_data import CourseData
from user_profile import UserProfile
from skills_assessment import SkillsAssessment
from recommendation_engine import RecommendationEngine

# debug toggle: set True while debugging URLs
DEBUG_SHOW_URLS = False

# --- Custom CSS for Professional Look (Deep Navy & Soft Teal Palette) ---
CUSTOM_CSS = """
<style>
/* Streamlit primary background color */
.stApp {
    background-color: #f8f9fa; /* Very light gray background */
}

/* Main header style */
h1 {
    color: #003366; /* Deep Navy Blue */
    text-align: center;
    font-size: 2.8rem;
    margin-bottom: 0.5rem;
}

/* Subheaders */
h2, h3 {
    color: #333333;
    border-bottom: 2px solid #e9ecef; /* Light divider */
    padding-bottom: 5px;
    margin-top: 20px;
}

/* Course Card Styling */
.course-card {
    background-color: white;
    border-radius: 12px;
    box-shadow: 0 6px 12px rgba(0, 51, 102, 0.1); /* Deeper, blue-tinted shadow */
    padding: 20px;
    margin-bottom: 25px;
    border-left: 5px solid #009688; /* Soft Teal Accent border */
}

/* Metric styling */
[data-testid="stMetric"] label {
    font-size: 14px;
    color: #6c757d;
}
[data-testid="stMetric"] div {
    font-size: 24px;
    font-weight: 700; /* Bolder font weight for metrics */
    color: #003366; /* Navy color for values */
}

/* Expander styling for phases */
.streamlit-expanderHeader {
    background-color: #e9f5f5; /* Very light teal background */
    border-radius: 8px;
    margin-top: 10px;
    color: #003366;
    font-weight: 600;
}

/* Customizing Streamlit status elements */
.stSuccess {
    background-color: #d4edda;
    color: #155724;
    border-radius: 6px;
    padding: 10px;
}
.stWarning {
    background-color: #fff3cd;
    color: #856404;
    border-radius: 6px;
    padding: 10px;
}

/* Skill Badges */
.skill-badge {
    background-color: #e0f2f1; /* Light teal badge background */
    color: #009688; /* Teal text */
    border-radius: 5px; 
    padding: 2px 8px; 
    font-size: 13px; 
    margin-right: 5px;
    display: inline-block;
}

/* Watch Button Style (YouTube Red remains, as it's functional branding) */
.youtube-btn {
    display:block; 
    text-align:center; 
    text-decoration:none; 
    background:#FF0000; 
    color:#fff;
    padding:10px 0; 
    border-radius:6px; 
    font-weight:700; 
    margin-top:15px;
    transition: background-color 0.2s;
}
.youtube-btn:hover {
    background-color: #CC0000;
}
</style>
"""

def initialize_session_state():
    if 'user_profile' not in st.session_state:
        st.session_state.user_profile = None
    if 'course_data' not in st.session_state:
        st.session_state.course_data = None
    if 'recommendations' not in st.session_state:
        st.session_state.recommendations = None
    if 'skill_gap' not in st.session_state:
        st.session_state.skill_gap = None
    if 'api_status' not in st.session_state:
        st.session_state.api_status = "unknown"
    
    # Critical fix for sticky path selector (kept)
    if 'role_selector' in st.session_state:
        del st.session_state['role_selector']


def refresh_real_courses(user_profile):
    with st.spinner("🔄 Fetching real courses from YouTube..."):
        try:
            course_data = CourseData(use_real_data=True)
            course_data.refresh_courses(user_profile.target_skills)
            
            course_count = len(course_data.get_all_courses())
            st.success(f"✅ Found {course_count} courses!")
            
            if course_count > 0:
                sources = course_data.get_all_courses()['source'].value_counts()
                if 'youtube_api' in sources:
                    st.session_state.api_status = "active"
                    st.success("🎬 Real YouTube courses loaded!")
                else:
                    st.session_state.api_status = "sample_fallback"
                    st.info("📚 Using sample data (API may be limited)")
            else:
                st.session_state.api_status = "no_data"
                st.warning("⚠️ No courses found")
                
            return course_data
            
        except Exception as e:
            st.session_state.api_status = "error"
            st.error(f"❌ Error loading courses: {e}")
            return CourseData(use_real_data=False)

def collect_user_input():
    st.header("👤 Your Profile & Goals")
    
    with st.form("user_profile_form", clear_on_submit=False):
        
        name = st.text_input("Enter your name", placeholder="John Doe")
        
        col_skills_1, col_skills_2 = st.columns(2)
        with col_skills_1:
            st.subheader("Current Skills")
            current_skills_input = st.text_input("e.g., python, sql, html", placeholder="python, javascript, sql", label_visibility="collapsed")
        with col_skills_2:
            st.subheader("Target Skills")
            target_skills_input = st.text_input("e.g., machine learning, aws, react", placeholder="machine learning, pandas, django, aws", label_visibility="collapsed")

        col_prefs_1, col_prefs_2 = st.columns(2)
        with col_prefs_1:
            experience_level = st.selectbox("Experience Level", ["beginner", "intermediate", "advanced"])
        with col_prefs_2:
            preferred_duration = st.slider("Preferred course duration (hours)", min_value=1, max_value=100, value=40)
        
        max_budget = 0.0
        learning_goals = "" 
        
        st.markdown("---")
        submitted = st.form_submit_button("🚀 Generate Personalized Recommendations")
        
        if submitted:
            current_skills = [skill.strip().lower() for skill in current_skills_input.split(',')] if current_skills_input else []
            target_skills = [skill.strip().lower() for skill in target_skills_input.split(',')] if target_skills_input else []
            if not name:
                st.error("Please enter your name")
                return None
            if not target_skills:
                st.warning("Please enter at least one target skill")
                return None
            return UserProfile(
                name=name,
                current_skills=current_skills,
                target_skills=target_skills,
                experience_level=experience_level,
                preferred_duration=preferred_duration,
                max_budget=max_budget,
                learning_goals=learning_goals
            )
    return None

def display_skill_assessment(user_profile, skills_assessor):
    st.header("📊 Skill Gap Analysis")
    skill_gap = skills_assessor.calculate_skill_gap(user_profile.current_skills, user_profile.target_skills)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Existing Target Skills", len(skill_gap['existing_skills']), delta="You know!")
    with col2:
        st.metric("Skills to Learn", len(skill_gap['missing_skills']), delta_color="inverse", delta="The Gap")
    with col3:
        st.metric("Skill Completion", f"{skill_gap['coverage_percentage']:.1f}%", delta_color="off", delta="Achieved")
        
    if skill_gap['missing_skills']:
        # Enhanced look for expanders
        with st.expander("🎯 View Your Skills to Learn", expanded=True):
            st.markdown(f"**Missing:** {', '.join(skill_gap['missing_skills'])}")
    if skill_gap['existing_skills']:
        with st.expander("✅ View Skills You Already Have"):
            st.markdown(f"**Known:** {', '.join(skill_gap['existing_skills'])}")
            
    return skill_gap

def display_recommendations(recommendations, recommender, user_profile):
    st.header("🎓 Recommended Courses")
    
    if recommendations is None or (hasattr(recommendations, 'empty') and recommendations.empty):
        st.warning("No suitable courses found. Try adjusting your preferences or checking your API connection.")
        return
    
    st.success(f"Found {len(recommendations)} highly relevant courses!")
    
    # --- COURSE CARD ENHANCEMENT ---
    for idx, (_, course) in enumerate(recommendations.iterrows(), 1):
        # Use a div with custom CSS class for the card look
        with st.markdown(f'<div class="course-card">', unsafe_allow_html=True):
            
            # --- Row 1: Title and Thumbnail ---
            col_title, col_thumbnail = st.columns([3, 1])
            with col_title:
                st.markdown(f"### {idx}. {course.get('title', 'Untitled')}")
                st.caption(f"📺 Channel: **{course.get('channel', 'Unknown')}** | 🌍 Platform: YouTube")
                
                # Skill Tags
                skills = course.get('skills', [])
                if skills:
                    # Use new custom badge class
                    skill_badges = ' '.join(f'<span class="skill-badge">{s.title()}</span>' for s in skills[:3])
                    st.markdown(f"**Skills:** {skill_badges}", unsafe_allow_html=True)

            with col_thumbnail:
                thumbnail = course.get('thumbnail') or ''
                if thumbnail:
                    st.image(thumbnail, use_column_width=True)
                else:
                    st.image("https://placehold.co/150x100/34495e/FFFFFF?text=COURSE+PREVIEW", use_column_width=True) # Changed placeholder color

            # --- Row 2: Metrics and Link ---
            col_level, col_duration, col_rating, col_score = st.columns(4)
            with col_level:
                st.metric("Level", str(course.get('level', 'Unknown')).title())
            with col_duration:
                st.metric("Duration", course.get('duration', 'N/A'))
            with col_rating:
                st.metric("Rating", f"{course.get('rating', 0):.1f}/5 ⭐")
            with col_score:
                st.metric("Relevance Score", f"{course.get('recommendation_score', 0):.3f}")

            # Watch Link (styled anchor link using custom class)
            youtube_url = course.get('url') or ''
            st.markdown(
                f'''
                <a href="{youtube_url}" target="_blank" rel="noopener noreferrer" class="youtube-btn">
                    ▶️ WATCH FULL COURSE ON YOUTUBE
                </a>
                ''',
                unsafe_allow_html=True
            )
        st.markdown('</div>', unsafe_allow_html=True) # Close course-card div
        
    # Explanation moved outside the card loop
    if not recommendations.empty:
        st.header("💡 Why We Recommend This")
        try:
            top_course_id = recommendations.iloc[0].get('id')
            explanation = recommender.explain_recommendation(top_course_id, user_profile)
            if 'error' not in explanation:
                st.info(f"**Top Recommendation:** {explanation.get('course_title', 'Unknown')}") 
                reasons = []
                if explanation.get('matched_skills'):
                    reasons.append(f"✅ Teaches your target skills: {', '.join(explanation['matched_skills'])}")
                if explanation.get('level_suitable'):
                    reasons.append("✅ Matches your experience level")
                if explanation.get('within_budget'):
                    reasons.append("✅ Fits your budget")
                if explanation.get('duration_appropriate'):
                    reasons.append("✅ Appropriate duration")
                if explanation.get('high_rating'):
                    reasons.append("✅ Highly rated by other learners")
                for r in reasons:
                    st.markdown(f"- {r}") 
                if 'overall_suitability' in explanation:
                    st.metric("Overall Suitability", explanation['overall_suitability'])
        except Exception as e:
            st.warning(f"Could not generate explanation: {e}")


def display_learning_path(user_profile, skills_assessor):
    st.header("🗺️ Learning Path Suggestions")
    available_roles = skills_assessor.get_available_roles()
    
    # 1. Determine the best default role based on the user's target skills
    if user_profile.target_skills:
        default_role_candidate = next((t for t in user_profile.target_skills if t in available_roles), available_roles[0])
    else:
        default_role_candidate = available_roles[0]

    # 2. Find the index of the default role in the available list
    try:
        default_index = available_roles.index(default_role_candidate)
    except ValueError:
        default_index = 0 

    # 3. Create the selectbox with the correct default value
    selected_role = st.selectbox(
        "Select a target role to see learning path:", 
        available_roles, 
        index=default_index,
        key="role_selector"
    )
    
    if selected_role:
        # Pass the selected role to the assessor
        learning_path = skills_assessor.suggest_learning_path(user_profile.current_skills, selected_role)
        
        # --- FIX IMPLEMENTATION: Use st.container() for reliable dynamic rendering ---
        with st.container():
            # Display the result based on the currently SELECTED role
            if learning_path and 'phases' in learning_path and learning_path['phases']:
                st.success(f"Learning Path for **{selected_role}**")
                
                for phase in learning_path['phases']:
                    with st.expander(f"Phase {phase.get('phase', 0)}: {phase.get('name', 'Untitled Phase')}"):
                        col1, col2 = st.columns([2, 1])
                        with col1:
                            st.markdown("**Skills to learn:**")
                            for skill in phase['skills']:
                                st.write(f"• {skill.title()}") # Capitalize skills for better look
                        with col2:
                            st.metric("Duration", phase.get('duration_estimate', 'N/A'))
                            st.caption(f"Focus: {phase.get('focus', 'General')}")
            else:
                st.warning(f"⚠️ Could not generate a learning path for **{selected_role}**. This role's phases may be missing from the SkillsAssessment configuration data.")
        # --- END FIX IMPLEMENTATION ---

def main():
    # --- FIX 1: Set initial_sidebar_state to collapsed ---
    st.set_page_config(page_title="Skillsync AI Course Recommender", page_icon="🎓", layout="wide", initial_sidebar_state="collapsed")
    
    # --- Inject Custom CSS ---
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    
    st.markdown('<h1 style="text-align:center; color:#1f77b4; font-size:2.5rem;">🎓 Skillsync AI Course Recommender</h1>', unsafe_allow_html=True)
    st.markdown("Discover personalized YouTube courses based on your skills and career goals")
    initialize_session_state()
    
    # --- RESTORED DATA SOURCE LOGIC (in sidebar, hidden on load) ---
    st.sidebar.header("🌐 Data Source")
    use_real_data = st.sidebar.radio("Choose data source:", ["Real YouTube Data", "Sample Data"], help="Real YouTube data fetches current courses from YouTube API")
    use_real_data_bool = use_real_data == "Real YouTube Data"
    if use_real_data_bool:
        try:
            from config.api_config import APIConfig
            if APIConfig.is_youtube_configured():
                st.sidebar.success("✅ YouTube API: ACTIVE & WORKING!")
                st.sidebar.info("🎉 Your API key is working! Real YouTube courses.")
            else:
                st.sidebar.warning("⚠️ YouTube API: Check configuration")
        except:
             st.sidebar.warning("⚠️ API Configuration not found.")
    # --- END RESTORED DATA SOURCE LOGIC ---

    user_profile = collect_user_input()
    if user_profile:
        st.session_state.user_profile = user_profile
        
        if use_real_data_bool:
            course_data = refresh_real_courses(user_profile)
        else:
            with st.spinner("Loading sample courses..."):
                course_data = CourseData(use_real_data=False)
                st.session_state.api_status = "sample_data"
                
        st.session_state.course_data = course_data
        skills_assessor = SkillsAssessment()
        recommender = RecommendationEngine(course_data)
        skill_gap = display_skill_assessment(user_profile, skills_assessor)
        st.session_state.skill_gap = skill_gap
        with st.spinner("Generating course recommendations..."):
            recommendations = recommender.recommend_courses(user_profile, top_n=5)
            st.session_state.recommendations = recommendations
        display_recommendations(recommendations, recommender, user_profile)
        display_learning_path(user_profile, skills_assessor)
        
        if not use_real_data_bool:
            st.sidebar.header("Refresh Data")
            if st.sidebar.button("🔄 Refresh with Real YouTube Data"):
                with st.spinner("Fetching real courses from YouTube..."):
                    real_course_data = refresh_real_courses(user_profile)
                    st.session_state.course_data = real_course_data
                    real_recommender = RecommendationEngine(real_course_data)
                    new_recommendations = real_recommender.recommend_courses(user_profile, top_n=5)
                    st.session_state.recommendations = new_recommendations
                    st.rerun()

if __name__ == "__main__":
    main()