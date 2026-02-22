from pydantic import ValidationError
from typing import Optional
from src.domain.schemas import JobPosting, JobAnalysis
from src.infrastructure.llm_client import ollama_client
import logging

logger = logging.getLogger(__name__)

class JobAnalyzer:
    def __init__(self):
        self.client = ollama_client

    async def analyze(self, posting: JobPosting) -> Optional[JobAnalysis]:
        """
        Extracts skills and seniority from a job posting using the LLM.
        """
        # Improved Prompt Engineering for specific JSON extraction
        prompt = f"""
        You are an expert technical recruiter and AI engineer. Your task is to perform **Entity Extraction** and **Normalization** from a job description.

        # Extraction Rules:
        1. **Atomicity**: Extract ONLY the name of the tool, skill, or concept. Remove phrases like "Experience in", "Knowledge of", "Familiar with", or "Working with".
        2. **Standardization**: Use industry-standard naming (e.g., use "Python" instead of "Python Programming", "Scikit-learn" instead of "Skalar", "REST API" instead of "Restful APIs").
        3. **No Duplicates**: If a skill is mentioned multiple times in different ways, merge them into one standard term.
        4. **Clean Strings**: Each list item must be a short string (max 3 words).

        # Data Structure:
        Return a valid JSON object with this exact schema:
        {{
            "seniority_level": "Junior | Mid-Level | Senior | Staff | Lead | Principal",
            "technical_skills": {{
                "languages": [],
                "frameworks": [],
                "cloud_infrastructure": [],
                "data_tools": [],
                "ai_concepts": []
            }},
            "soft_skills": [],
            "experience_requirements": [],
            "education": [],
            "extracted_technical_terms": []
        }}

        # Field Guidelines:
        - 'seniority_level': Infer based on years of experience or title. Default to 'Mid-Level' if unclear.
        - 'ai_concepts': Include terms like LLM, RAG, Fine-tuning, NLP, Computer Vision, etc.
        - 'experience_requirements': Extract ONLY the core requirement (e.g., "5+ years in Backend", "Lead experience").
        - 'education': Extract degree and major (e.g., "Bachelor's Computer Science").
        - 'extracted_technical_terms': Extract all specific technical skills, tools, frameworks, and methodologies mentioned in the text exactly as written. This will be used to discover new out-of-vocabulary skills.

        # Input Data:
        Job Title: {posting.title}
        Company: {posting.company}
        Job Description:
        {posting.content}

        Final Note: Return ONLY the JSON object. Do not include markdown code blocks (```json) or any conversational text.
        """

        try:
            response_data = await self.client.generate_json(prompt)
            
            # Additional validation layer using Pydantic
            analysis = JobAnalysis(**response_data)
            return analysis
        
        except ValidationError as e:
            logger.error(f"Validation error for job {posting.id}: {e}")
            return None
        except Exception as e:
            logger.error(f"Analysis failed for job {posting.id}: {e}")
            return None
