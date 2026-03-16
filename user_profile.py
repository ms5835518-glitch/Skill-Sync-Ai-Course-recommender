from typing import List, Dict, Any
from dataclasses import dataclass

@dataclass
class UserProfile:
    """Class to represent user profile and preferences"""
    name: str
    current_skills: List[str]
    target_skills: List[str]
    experience_level: str  # beginner, intermediate, advanced
    preferred_duration: int  # in hours
    max_budget: float
    learning_goals: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert user profile to dictionary"""
        return {
            'name': self.name,
            'current_skills': self.current_skills,
            'target_skills': self.target_skills,
            'experience_level': self.experience_level,
            'preferred_duration': self.preferred_duration,
            'max_budget': self.max_budget,
            'learning_goals': self.learning_goals
        }