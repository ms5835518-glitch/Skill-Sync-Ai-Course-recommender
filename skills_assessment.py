from typing import List, Dict, Any



class SkillsAssessment:

    def __init__(self):

        self.skill_categories = {

            'programming': ['python', 'javascript', 'java', 'c++', 'go', 'rust'],

            'web_development': ['html', 'css', 'react', 'django', 'flask', 'node.js'],

            'data_science': ['pandas', 'numpy', 'machine learning', 'data analysis', 'statistics'],

            'cloud_devops': ['aws', 'docker', 'kubernetes', 'ci/cd', 'terraform'],

            'mobile': ['react native', 'flutter', 'ios', 'android'],

            'databases': ['sql', 'mongodb', 'postgresql', 'database design']

        }

       

        # Role skill requirements with more comprehensive skill sets

        self.role_skill_requirements = {

            'data_scientist': ['python', 'statistics', 'machine learning', 'pandas', 'data visualization', 'sql', 'numpy'],

            'data_analyst': ['python', 'sql', 'excel', 'data analysis', 'statistics', 'data visualization'],

            'web_developer': ['javascript', 'html', 'css', 'react', 'node.js', 'git', 'web development'],

            'frontend_developer': ['javascript', 'html', 'css', 'react', 'typescript', 'ui/ux'],

            'backend_developer': ['python', 'java', 'node.js', 'sql', 'apis', 'docker'],

            'mobile_developer': ['javascript', 'react native', 'ios', 'android', 'mobile ui', 'java', 'swift'],

            'devops_engineer': ['aws', 'docker', 'kubernetes', 'ci/cd', 'infrastructure', 'linux', 'python'],

            'full_stack': ['python', 'javascript', 'react', 'django', 'sql', 'aws', 'html', 'css'],

            'machine_learning_engineer': ['python', 'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'statistics'],

            'cloud_engineer': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'networking']

        }

   

    def assess_skill_level(self, skill: str, experience_years: float, projects_count: int) -> str:

        """Assess skill level based on experience and projects"""

        # Input validation

        if experience_years < 0 or projects_count < 0:

            raise ValueError("Experience years and projects count must be non-negative")

       

        # Calculate weighted score

        score = experience_years * 0.6 + min(projects_count, 10) * 0.4

       

        if score < 1:

            return 'beginner'

        elif score < 3:

            return 'intermediate'

        else:

            return 'advanced'

   

    def get_available_roles(self) -> List[str]:

        """Return list of available target roles"""

        return list(self.role_skill_requirements.keys())

   

    def recommend_skill_path(self, current_skills: List[str], target_role: str) -> Dict[str, Any]:

        """Recommend skills to learn based on target role with detailed analysis"""

        # Input validation

        if not current_skills:

            current_skills = []

       

        if not isinstance(current_skills, list):

            raise TypeError("current_skills must be a list")

       

        if target_role not in self.role_skill_requirements:

            available_roles = self.get_available_roles()

            return {

                'error': f"Target role '{target_role}' not found. Available roles: {', '.join(available_roles)}",

                'missing_skills': [],

                'existing_skills': [],

                'priority_skills': [],

                'role_found': False

            }

       

        required_skills = self.role_skill_requirements[target_role]

       

        # Normalize skill names for comparison (lowercase and strip)

        current_skills_normalized = [skill.lower().strip() for skill in current_skills]

        required_skills_normalized = [skill.lower().strip() for skill in required_skills]

       

        # Find missing and existing skills

        missing_skills = [skill for skill in required_skills_normalized

                         if skill not in current_skills_normalized]

        existing_skills = [skill for skill in required_skills_normalized

                          if skill in current_skills_normalized]

       

        # Categorize missing skills by priority

        priority_skills = self._categorize_skill_priority(missing_skills, target_role)

       

        return {

            'missing_skills': missing_skills,

            'existing_skills': existing_skills,

            'priority_skills': priority_skills,

            'completion_percentage': len(existing_skills) / len(required_skills) * 100,

            'role_found': True,

            'total_skills_required': len(required_skills)

        }

   

    def _categorize_skill_priority(self, missing_skills: List[str], target_role: str) -> Dict[str, List[str]]:

        """Categorize missing skills by priority level"""

        # Define core skills for each role (these are highest priority)

        core_skills_map = {

            'data_scientist': ['python', 'machine learning', 'statistics'],

            'web_developer': ['javascript', 'html', 'css'],

            'mobile_developer': ['javascript', 'mobile ui'],

            'devops_engineer': ['aws', 'docker', 'linux'],

            'full_stack': ['python', 'javascript', 'sql'],

            'machine_learning_engineer': ['python', 'machine learning', 'deep learning'],

            'cloud_engineer': ['aws', 'docker', 'networking']

        }

       

        core_skills = core_skills_map.get(target_role, [])

        high_priority = []

        medium_priority = []

        low_priority = []

       

        for skill in missing_skills:

            if skill in core_skills:

                high_priority.append(skill)

            elif any(cat in skill for cat in ['cloud', 'aws', 'azure', 'gcp', 'docker', 'kubernetes']):

                high_priority.append(skill)

            elif any(cat in skill for cat in ['machine', 'learning', 'deep', 'ai']):

                high_priority.append(skill)

            elif any(cat in skill for cat in ['database', 'sql', 'data']):

                medium_priority.append(skill)

            else:

                low_priority.append(skill)

       

        return {

            'high_priority': high_priority,

            'medium_priority': medium_priority,

            'low_priority': low_priority

        }

   

    def calculate_skill_gap(self, current_skills: List[str], target_skills: List[str]) -> Dict[str, Any]:

        """Calculate gap between current and target skills with enhanced analysis"""

        # Input validation

        if not current_skills:

            current_skills = []

        if not target_skills:

            target_skills = []

       

        if not isinstance(current_skills, list) or not isinstance(target_skills, list):

            raise TypeError("Both current_skills and target_skills must be lists")

       

        # Normalize skill names

        current_skills_normalized = [skill.lower().strip() for skill in current_skills]

        target_skills_normalized = [skill.lower().strip() for skill in target_skills]

       

        # Calculate gaps

        missing_skills = [skill for skill in target_skills_normalized

                         if skill not in current_skills_normalized]

        existing_skills = [skill for skill in target_skills_normalized

                          if skill in current_skills_normalized]

        extra_skills = [skill for skill in current_skills_normalized

                       if skill not in target_skills_normalized]

       

        # Calculate percentages

        total_target = len(target_skills_normalized)

        gap_percentage = (len(missing_skills) / total_target * 100) if total_target > 0 else 0

        coverage_percentage = (len(existing_skills) / total_target * 100) if total_target > 0 else 0

       

        # Categorize missing skills

        categorized_missing = self._categorize_missing_skills(missing_skills)

       

        return {

            'missing_skills': missing_skills,

            'existing_skills': existing_skills,

            'extra_skills': extra_skills,

            'gap_percentage': gap_percentage,

            'coverage_percentage': coverage_percentage,

            'categorized_missing_skills': categorized_missing,

            'total_target_skills': total_target,

            'skills_to_learn_count': len(missing_skills)

        }

   

    def _categorize_missing_skills(self, missing_skills: List[str]) -> Dict[str, List[str]]:

        """Categorize missing skills into skill categories"""

        categorized = {category: [] for category in self.skill_categories.keys()}

        categorized['other'] = []

       

        for skill in missing_skills:

            skill_found = False

            for category, skills in self.skill_categories.items():

                if skill in skills:

                    categorized[category].append(skill)

                    skill_found = True

                    break

            if not skill_found:

                categorized['other'].append(skill)

       

        # Remove empty categories

        return {k: v for k, v in categorized.items() if v}

   

    def suggest_learning_path(self, current_skills: List[str], target_role: str) -> Dict[str, Any]:

        """Suggest a complete learning path for target role"""

        skill_analysis = self.recommend_skill_path(current_skills, target_role)

       

        if not skill_analysis['role_found']:

            return skill_analysis

       

        learning_path = {

            'target_role': target_role,

            'current_progress': skill_analysis['completion_percentage'],

            'phases': []

        }

       

        # Phase 1: Core fundamentals

        if skill_analysis['priority_skills']['high_priority']:

            learning_path['phases'].append({

                'phase': 1,

                'name': 'Core Fundamentals',

                'skills': skill_analysis['priority_skills']['high_priority'][:3],  # Limit to 3 skills per phase

                'duration_estimate': '2-3 months',

                'focus': 'Build strong foundation in essential skills'

            })

       

        # Phase 2: Intermediate skills

        remaining_high_priority = skill_analysis['priority_skills']['high_priority'][3:]

        medium_priority = skill_analysis['priority_skills']['medium_priority']

       

        phase2_skills = remaining_high_priority + medium_priority[:2]

        if phase2_skills:

            learning_path['phases'].append({

                'phase': 2,

                'name': 'Intermediate Development',

                'skills': phase2_skills,

                'duration_estimate': '3-4 months',

                'focus': 'Develop specialized skills and build projects'

            })

       

        # Phase 3: Advanced topics

        low_priority = skill_analysis['priority_skills']['low_priority']

        if low_priority:

            learning_path['phases'].append({

                'phase': 3,

                'name': 'Advanced Specialization',

                'skills': low_priority,

                'duration_estimate': '2-3 months',

                'focus': 'Master advanced concepts and prepare for role'

            })

       

        return learning_path



# Example usage and testing

if __name__ == "__main__":

    # Test the SkillsAssessment class

    assessment = SkillsAssessment()

   

    # Test skill level assessment

    print("Skill Level Assessment:")

    print(f"Python: {assessment.assess_skill_level('python', 2.5, 5)}")

    print(f"JavaScript: {assessment.assess_skill_level('javascript', 0.5, 1)}")

    print()

   

    # Test skill gap analysis

    current_skills = ['python', 'sql', 'html']

    target_skills = ['python', 'machine learning', 'pandas', 'docker', 'aws']

   

    gap_analysis = assessment.calculate_skill_gap(current_skills, target_skills)

    print("Skill Gap Analysis:")

    print(f"Missing skills: {gap_analysis['missing_skills']}")

    print(f"Existing skills: {gap_analysis['existing_skills']}")

    print(f"Gap percentage: {gap_analysis['gap_percentage']:.1f}%")

    print()

   

    # Test role-based skill path

    role_recommendation = assessment.recommend_skill_path(current_skills, 'data_scientist')

    print("Role-based Skill Path (Data Scientist):")

    print(f"Missing skills: {role_recommendation['missing_skills']}")

    print(f"Priority skills: {role_recommendation['priority_skills']}")

    print(f"Completion: {role_recommendation['completion_percentage']:.1f}%")

    print()

   

    # Test learning path suggestion

    learning_path = assessment.suggest_learning_path(current_skills, 'data_scientist')

    print("Suggested Learning Path:")

    for phase in learning_path['phases']:

        print(f"Phase {phase['phase']}: {phase['name']}")

        print(f"  Skills: {', '.join(phase['skills'])}")

        print(f"  Duration: {phase['duration_estimate']}")

        print(f"  Focus: {phase['focus']}")

        print()