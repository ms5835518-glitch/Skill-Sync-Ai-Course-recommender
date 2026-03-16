# streamlit_app.py
import streamlit as st
import pandas as pd
from pathlib import Path

from course_data import CourseData
from user_profile import UserProfile
from skills_assessment import SkillsAssessment
from recommendation_engine import RecommendationEngine

# Auth helpers
from auth import login_form, logout

# Path to assets (CSS / images)
ASSETS_DIR = Path("assets")
ASSETS_DIR.mkdir(exist_ok=True)

UPLOADED_LOGO_PATH = "/mnt/data/480d3e4e-f4f5-4431-85ec-b63c7c005308.png"


def load_css_file(fn: Path):
    if fn.exists():
        css_text = fn.read_text(encoding="utf-8")
        st.markdown(f"<style>{css_text}</style>", unsafe_allow_html=True)


def initialize_session_state():
    defaults = {
        "user_profile": None,
        "course_data": None,
        "recommendations": None,
        "skill_gap": None,
        "api_status": "unknown",
        "auth_user": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
    if "role_selector" in st.session_state:
        del st.session_state["role_selector"]


def refresh_real_courses(user_profile):
    with st.spinner("🔄 Fetching real courses from YouTube..."):
        try:
            course_data = CourseData(use_real_data=True)
            course_data.refresh_courses(user_profile.target_skills)
            course_count = len(course_data.get_all_courses())

            st.success(f"✅ Found {course_count} courses!")

            if course_count > 0 and 'source' in course_data.get_all_courses().columns:
                sources = course_data.get_all_courses()['source'].value_counts()
                if 'youtube_api' in sources:
                    st.session_state.api_status = "active"
                else:
                    st.session_state.api_status = "sample_fallback"
                    st.info("📚 Using sample data (API may be limited)")
            elif course_count == 0:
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
        name = st.text_input("Enter your name", placeholder="Madhusudhan")

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Current Skills")
            current_skills_input = st.text_input(
                "e.g., python, sql, html",
                placeholder="python, javascript, sql",
                label_visibility="collapsed"
            )
        with col2:
            st.subheader("Target Skills")
            target_skills_input = st.text_input(
                "e.g., machine learning, aws, react",
                placeholder="machine learning, pandas, django, aws",
                label_visibility="collapsed"
            )

        pref_col1, pref_col2 = st.columns(2)
        with pref_col1:
            experience_level = st.selectbox("Experience Level", ["beginner", "intermediate", "advanced"])
        with pref_col2:
            preferred_duration = st.slider("Preferred course duration (hours)", 1, 100, 40)

        max_budget = 0.0
        learning_goals = ""
        st.markdown("---")
        submitted = st.form_submit_button("🚀 Generate Personalized Recommendations")

        if submitted:
            INVALID_WORDS = {'python', 'java', 'javascript', 'react', 'sql', 'html', 'css',
                             'ml', 'ai', 'cloud', 'developer', 'engineer'}

            if not name:
                st.error("Please enter your name.")
                return None

            clean_name = name.strip()
            parts = clean_name.lower().split()

            if len(clean_name) < 2 or not any(c.isalpha() for c in clean_name):
                st.error("Please enter a valid name.")
                return None

            if len(parts) == 1 and parts[0] in INVALID_WORDS:
                st.error("Please enter a real person name, not a skill.")
                return None

            formatted_name = " ".join(p.capitalize() for p in clean_name.split())

            current_skills = [s.strip().lower() for s in current_skills_input.split(',')] if current_skills_input else []
            target_skills = [s.strip().lower() for s in target_skills_input.split(',')] if target_skills_input else []

            if not target_skills:
                st.warning("Please enter at least one target skill.")
                return None

            return UserProfile(
                name=formatted_name,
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

    c1, c2, c3 = st.columns(3)
    with c1: st.metric("Existing Target Skills", len(skill_gap["existing_skills"]))
    with c2: st.metric("Skills to Learn", len(skill_gap["missing_skills"]))
    with c3: st.metric("Skill Completion", f"{skill_gap['coverage_percentage']:.1f}%")

    if skill_gap["missing_skills"]:
        with st.expander("🎯 View Your Skills to Learn", expanded=True):
            st.write(", ".join(skill_gap["missing_skills"]))

    return skill_gap


def render_course_detail(label, value):
    return f"""
        <div class="course-detail-group">
        <span class="course-detail-label">{label}</span>
        <span class="course-detail-value">{value}</span>
        </div>
    """


def display_recommendations(recommendations, recommender, user_profile):
    st.header("🎓 Recommended Courses")
    if recommendations is None or (hasattr(recommendations, "empty") and recommendations.empty):
        st.warning("No suitable courses found.")
        return

    st.success(f"Found {len(recommendations)} relevant courses")
    st.markdown('<div class="scrollable-content">', unsafe_allow_html=True)

    for idx, (_, course) in enumerate(recommendations.iterrows(), 1):
        st.markdown('<div class="course-card">', unsafe_allow_html=True)

        col_title, col_thumb = st.columns([3, 1])
        with col_title:
            st.subheader(f"{idx}. {course.get('title', 'Untitled')}")
            skills = course.get('skills') or []
            st.markdown(f'<div class="skills-list">Skills: {", ".join([s.title() for s in skills])}</div>', unsafe_allow_html=True)

        with col_thumb:
            thumb = course.get('thumbnail', '')
            if thumb:
                st.image(thumb, use_column_width=True)
            else:
                st.image("https://placehold.co/150x100/34495e/FFFFFF?text=COURSE+PREVIEW", use_column_width=True)

        m1, m2, m3, m4 = st.columns(4)
        with m1: st.markdown(render_course_detail("Level", course.get('level', 'N/A')), unsafe_allow_html=True)
        with m2: st.markdown(render_course_detail("Duration", course.get('duration', 'N/A')), unsafe_allow_html=True)
        with m3: st.markdown(render_course_detail("Provider", course.get('provider', course.get('platform', 'N/A'))), unsafe_allow_html=True)
        with m4:
            rating = course.get('rating', 'N/A')
            try: rating = f"{float(rating):.1f}/5 ⭐"
            except: rating = str(rating)
            st.markdown(render_course_detail("Rating", rating), unsafe_allow_html=True)

        url = str(course.get('url') or "").strip()
        if url:
            if not url.startswith("http"):
                url = "https://" + url.lstrip("/")
            st.markdown(f'<a class="youtube-btn" href="{url}" target="_blank">▶️ Watch</a>', unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


def main():
    st.set_page_config(
        page_title="SkillSync AI Course Recommender",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    initialize_session_state()

    # 🎨 Title + Subtitle CSS
    st.markdown("""
    <style>
    .big-title {
        font-size: 52px;
        font-weight: 900;
        text-align: center;
        margin-top: 5px;
        margin-bottom: 5px;
    }
    .sub-title {
        font-size: 20px;
        font-weight: 500;
        text-align: center;
        margin-top: -5px;
        margin-bottom: 30px;
        color: #444;
    }
    </style>
    """, unsafe_allow_html=True)

    if not st.session_state.get('auth_user'):
        returned = login_form()
        if returned and not st.session_state.get('auth_user'):
            st.session_state['auth_user'] = returned
        if st.session_state.get('auth_user'):
            st.experimental_rerun()
        st.stop()

    # 🏷 Show Big Title + Centered Subtitle
    st.markdown('<div class="big-title">🎓 SkillSync AI Course Recommender</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Discover personalized YouTube courses based on your skills and career goals</div>', unsafe_allow_html=True)

    st.sidebar.header("🌐 Data Source")
    use_real_data = st.sidebar.radio("Choose data source:", ["Real YouTube Data", "Sample Data"])
    st.sidebar.markdown("---")
    st.sidebar.write(f"Signed in as: **{st.session_state.get('auth_user')}**")

    if st.sidebar.button("Logout"):
        logout()
        st.experimental_rerun()

    user_profile = collect_user_input()
    if user_profile:
        st.session_state.user_profile = user_profile

        if use_real_data == "Real YouTube Data":
            course_data = refresh_real_courses(user_profile)
        else:
            course_data = CourseData(use_real_data=False)
            st.session_state.api_status = "sample_data"

        st.session_state.course_data = course_data
        skills_assessor = SkillsAssessment()
        recommender = RecommendationEngine(course_data)

        skill_gap = display_skill_assessment(user_profile, skills_assessor)
        st.session_state.skill_gap = skill_gap

        with st.spinner("Generating recommendations..."):
            recommendations = recommender.recommend_courses(user_profile, top_n=5)
            st.session_state.recommendations = recommendations

        display_recommendations(recommendations, recommender, user_profile)


if __name__ == "__main__":
    main()
