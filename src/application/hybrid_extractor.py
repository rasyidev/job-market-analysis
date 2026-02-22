import collections
import re
from typing import Dict, List, Set, Tuple
from rapidfuzz import fuzz, process
from src.domain.taxonomy import SKILL_TAXONOMY

class HybridSkillExtractor:
    def __init__(self, fuzzy_threshold: float = 85.0):
        self.taxonomy = SKILL_TAXONOMY
        self.fuzzy_threshold = fuzzy_threshold
        self._build_extractors()

    def _build_extractors(self):
        """
        Builds compiled regex patterns and a flat vocabulary for fuzzy matching.
        """
        self.regex_patterns = {}
        self.fuzzy_vocabulary = {}  # alias -> standardized_name
        self.fuzzy_choices = []     # list of all eligible aliases for rapidfuzz

        for category in self.taxonomy.get("categories", []):
            for skill in category.get("skills", []):
                std_name = skill["standardized_name"]
                aliases = skill.get("aliases", [])
                
                # 1. Build Regex (Exact & Word Boundary)
                escaped_aliases = []
                for alias in aliases:
                    escaped_alias = re.escape(alias.lower())
                    if "+" in alias or "#" in alias:
                        escaped_aliases.append(r'(?<!\w)' + escaped_alias + r'(?!\w)')
                    else:
                        escaped_aliases.append(r'\b' + escaped_alias + r'\b')
                        
                    # 2. Build Fuzzy Vocabulary
                    # RULE: Acronyms or very short words (<= 2 chars) are NOT fuzzy matched
                    # to prevent massive false positives (e.g., matching "it" to "git" or "r").
                    if len(alias) > 2:
                        self.fuzzy_vocabulary[alias.lower()] = std_name
                        self.fuzzy_choices.append(alias.lower())

                pattern_str = "|".join(escaped_aliases)
                self.regex_patterns[std_name] = re.compile(pattern_str, re.IGNORECASE)

    def extract_skills(self, text: str) -> List[str]:
        """
        Extracts skills using a Two-Pass Hybrid Approach.
        """
        if not text:
            return []

        found_skills = set()
        text_lower = text.lower()
        
        # PASS 1: Regex Exact Matching (Fast & Highly Accurate)
        for std_name, pattern in self.regex_patterns.items():
            for match in pattern.finditer(text_lower):
                # We found a match, but we need to ensure it's not part of a job title
                # e.g., "Machine Learning Engineer", "Computer Vision Specialist"
                match_end = match.end()
                
                # Look at the next few words (up to 20 chars) after the match
                following_text = text_lower[match_end:match_end+20]
                
                # Check for immediate job title words
                title_words = ["engineer", "specialist", "expert", "analyst", "developer", "architect", "researcher", "manager", "lead", "director"]
                is_job_title = False
                
                # Check if the next word is a title word
                words_after = re.findall(r'\b\w+\b', following_text)
                if words_after and words_after[0] in title_words:
                    is_job_title = True
                    
                if not is_job_title:
                    print(f"DEBUG PASS 1: matched {std_name} via regex")
                    found_skills.add(std_name)
                    break # Found the skill legitimately, no need to check other matches for this skill
        words = re.findall(r'\b\w+\b', text_lower)
        
        candidates = set(words) # Unigrams
        for i in range(len(words) - 1):
            candidates.add(f"{words[i]} {words[i+1]}")
        for i in range(len(words) - 2):
            candidates.add(f"{words[i]} {words[i+1]} {words[i+2]}")
            
        for candidate in candidates:
            # Skip very short candidates
            if len(candidate) <= 3:
                continue
                
            # If candidate is a single word, use fuzz.ratio with 80% threshold
            if " " not in candidate:
                single_word_choices = [c for c in self.fuzzy_choices if " " not in c]
                best_match = process.extractOne(candidate, single_word_choices, scorer=fuzz.ratio)
                
                if best_match:
                    match_str, score, _ = best_match
                    
                    # Strict threshold for very short acronyms like API
                    if match_str == "api":
                        if candidate not in ["api", "apis"]:
                            continue
                            
                    if score >= 80.0 and abs(len(candidate) - len(match_str)) <= 2:
                        # Anti-false-positive dictionary
                        if match_str in ["r", "c", "c++", "c#", "ml", "dl", "ai", "cv", "nlp", "llm"]: continue
                        if candidate in ["data", "learning", "machine", "vision", "language", "processing", "engineer", "analyst", "science", "scientist", "developer", "cloud"]: continue
                        found_skills.add(self.fuzzy_vocabulary[match_str])
            
            # If candidate is a multi-word n-gram, use token_sort_ratio
            else:
                multi_word_choices = [c for c in self.fuzzy_choices if " " in c]
                best_match = process.extractOne(candidate, multi_word_choices, scorer=fuzz.token_sort_ratio)
                
                if best_match:
                    match_str, score, _ = best_match
                    
                    # We need a strict score (90+) and we CANNOT allow massive length differences.
                    # e.g., "apps on amazon web services" (27 chars) matching "api development" (15 chars) is bad.
                    if score >= 90.0 and abs(len(candidate) - len(match_str)) <= 6:
                        
                        # Prevent 'API Development' from matching random API phrases
                        if match_str == "api development" and "api" not in candidate.split(): continue
                        if match_str == "computer vision" and "vision" not in candidate.split(): continue
                        if match_str == "machine learning" and "learning" not in candidate.split(): continue
                        if match_str == "data visualization" and "visual" not in candidate and "viz" not in candidate: continue
                        if match_str == "apache spark" and "spark" not in candidate.split(): continue
                        
                        # Prevent job titles from bleeding into skills
                        # Find where this candidate appears in the original text
                        idx = text_lower.find(candidate)
                        if idx != -1:
                            following_text = text_lower[idx + len(candidate):idx + len(candidate) + 20]
                            words_after = re.findall(r'\b\w+\b', following_text)
                            if words_after and words_after[0] in ["engineer", "specialist", "expert", "analyst", "developer", "architect", "researcher", "manager", "lead", "director"]:
                                continue
                        
                        found_skills.add(self.fuzzy_vocabulary[match_str])

        # Overlap Resolution
        if "Spark MLlib" in found_skills and "Apache Spark" in found_skills:
            # If "spark" only appears immediately followed by "mllib", remove "Apache Spark"
            # unless other specific aliases are present
            standalone_spark = len(re.findall(r'\bspark\b(?!\s+mllib)', text_lower)) > 0
            has_other_spark = any(alias in text_lower for alias in ["apache spark", "pyspark", "sparksql", "databricks"])
            if not standalone_spark and not has_other_spark:
                found_skills.remove("Apache Spark")

        return sorted(list(found_skills))
