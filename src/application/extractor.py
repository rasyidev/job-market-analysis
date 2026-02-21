import re
from typing import Dict, List, Set
from src.domain.taxonomy import SKILL_TAXONOMY

class RegexSkillExtractor:
    def __init__(self):
        self.taxonomy = SKILL_TAXONOMY
        self._build_regex_patterns()

    def _build_regex_patterns(self):
        """
        Builds compiled regex patterns for all skills to optimize performance.
        Structure: self.patterns = { "Python": re.compile(...), "SQL": re.compile(...) }
        """
        self.patterns = {}
        for category in self.taxonomy.get("categories", []):
            for skill in category.get("skills", []):
                std_name = skill["standardized_name"]
                aliases = skill.get("aliases", [])
                
                # Escape aliases, handle edge cases for c++ and c#
                escaped_aliases = []
                for alias in aliases:
                    escaped_alias = re.escape(alias.lower())
                    # Custom word boundaries to handle +, # which are non-word chars
                    if "+" in alias or "#" in alias:
                        escaped_aliases.append(r'(?:\b|\s|^)' + escaped_alias + r'(?:\b|\s|$)')
                    else:
                        escaped_aliases.append(r'\b' + escaped_alias + r'\b')

                # Create an OR matching group for all aliases of this skill
                pattern_str = "|".join(escaped_aliases)
                self.patterns[std_name] = re.compile(pattern_str, re.IGNORECASE)

    def extract_skills(self, text: str) -> List[str]:
        """
        Extracts standardized skill names from a given text.
        """
        if not text:
            return []

        found_skills = set()
        
        # We do a fast regex search for each skill's aliases in the text
        for std_name, pattern in self.patterns.items():
            if pattern.search(text):
                found_skills.add(std_name)
                
        return sorted(list(found_skills))

    def extract_categorized_skills(self, text: str) -> Dict[str, List[str]]:
        """
        Extracts skills and organizes them into their taxonomy categories.
        """
        found_skills = self.extract_skills(text)
        categorized = {
            "programming_languages": [],
            "frameworks": [],
            "cloud_infrastructure": [],
            "data_tools": [],
            "ai_concepts": [],
            "mathematics": [],
            "visualization": []
        }
        
        # Mapping taxonomy category names to our expected JSON schema categories if applicable
        category_map = {
            "Programming & Software Engineering": "programming_languages",
            "Frameworks & Libraries": "frameworks",
            "MLOps & Infrastructure": "cloud_infrastructure",
            "Data Engineering & Big Data": "data_tools",
            "AI & Machine Learning Core": "ai_concepts",
            "Generative AI & LLM": "ai_concepts",
            "Mathematics & Statistics": "mathematics",
            "Visualization & BI": "visualization"
        }
        
        for category in self.taxonomy.get("categories", []):
            cat_name = category_map.get(category.get("name"), "data_tools")
            for skill in category.get("skills", []):
                if skill["standardized_name"] in found_skills:
                    if cat_name in categorized:
                        categorized[cat_name].append(skill["standardized_name"])
                        
        return categorized
