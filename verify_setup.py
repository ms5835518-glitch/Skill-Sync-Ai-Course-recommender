# verify_setup.py
import os
import sys

def check_files():
    required_files = [
        'streamlit_app.py',
        'course_data.py', 
        'recommendation_engine.py',
        'skills_assessment.py',
        'user_profile.py',
        'api_clients/__init__.py',
        'api_clients/coursera_client.py',
        'api_clients/udemy_client.py', 
        'api_clients/edx_client.py',
        'config/__init__.py',
        'config/api_config.py',
        '.env'
    ]
    
    print("🔍 Checking project structure...")
    print("=" * 50)
    
    all_files_ok = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path:30} - FOUND")
        else:
            print(f"❌ {file_path:30} - MISSING")
            all_files_ok = False
    
    print("=" * 50)
    if all_files_ok:
        print("🎉 All files are present! You can run the app.")
        print("\nRun: streamlit run streamlit_app.py")
    else:
        print("💥 Some files are missing. Please create them.")
    
    return all_files_ok

if __name__ == "__main__":
    check_files()