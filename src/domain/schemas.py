from pydantic import BaseModel
from typing import List, Dict, Optional

class JobPosting(BaseModel):
    id: str
    title: str
    company: str
    content: str
    url: Optional[str] = None
    location: Optional[str] = None

class TechnicalSkills(BaseModel):
    languages: List[str] = []
    frameworks: List[str] = []
    cloud_infrastructure: List[str] = []
    data_tools: List[str] = []
    ai_concepts: List[str] = []

class JobAnalysis(BaseModel):
    seniority_level: str
    technical_skills: TechnicalSkills
    soft_skills: List[str] = []
    experience_requirements: List[str] = []
    education: List[str] = []
    extracted_technical_terms: List[str] = []
