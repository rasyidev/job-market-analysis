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
                        escaped_aliases.append(r'(?:\b|\s|^)' + escaped_alias + r'(?:\b|\s|$)')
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
            if pattern.search(text_lower):
                found_skills.add(std_name)
                # Optimization: we could remove matched text here to save Pass 2 time,
                # but a simple implementation is to just let Pass 2 run on the whole text.

        # PASS 2: Token-based Fuzzy Matching
        # We split the text into words. We will test unigrams and bigrams.
        words = re.findall(r'\b\w+\b', text_lower)
        
        candidates = set(words) # Unigrams
        
        # Add Bigrams (e.g., "machine" + "learning" = "machine learning")
        for i in range(len(words) - 1):
            candidates.add(f"{words[i]} {words[i+1]}")
            
        # Add Trigrams (e.g., "natural" + "language" + "processing")
        for i in range(len(words) - 2):
            candidates.add(f"{words[i]} {words[i+1]} {words[i+2]}")
            
        # Evaluate candidates against our fuzzy vocabulary
        for candidate in candidates:
            # Skip short candidates that shouldn't be fuzzy matched
            if len(candidate) <= 3:
                continue
                
            # Find the best match using rapidfuzz token_sort_ratio
            best_match = process.extractOne(
                candidate,
                self.fuzzy_choices,
                scorer=fuzz.ratio
            )
            
            if best_match:
                match_str, score, _ = best_match
                # We need a strict threshold because short candidate words easily match long aliases
                # if WRatio is used. fuzz.ratio is stricter.
                # Threshold ~83 catches "Pyhton" -> "python"
                if score >= 80.0:
                    # Additional check: Don't allow massive length discrepancies
                    if abs(len(candidate) - len(match_str)) <= 2:
                        
                        # PREVENT FALSE POSITIVES FOR GENERIC/SHORT TERMS
                        # 1. 'web services' should not flexibly match 'amazon web services' 
                        if match_str == "web services" and candidate != "web services":
                            continue
                            
                        # 2. 'computer vision' vs 'natural languge processing' (often 'processing' or 'vision' gets confused)
                        if match_str == "computer vision" and candidate not in ["computer vision", "computr vision"]:
                            continue
                            
                        found_skills.add(self.fuzzy_vocabulary[match_str])

        return sorted(list(found_skills))
