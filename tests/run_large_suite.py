import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.application.hybrid_extractor import HybridSkillExtractor
import sys

def load_test_cases(filepath: str) -> list:
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: {filepath} not found.")
        sys.exit(1)

def run_large_test_suite():
    extractor = HybridSkillExtractor(fuzzy_threshold=80.0)
    
    test_cases = load_test_cases('tests/data/job_postings.json')
    
    passed = 0
    total = len(test_cases)
    
    print(f"Running {total} Real-World Test Cases for Hybrid Extractor...\n")
    
    for i, test in enumerate(test_cases, 1):
        text = test["description"]
        expected = test["expected_skills"]
        
        result = extractor.extract_skills(text)
        
        if set(result) == set(expected):
            passed += 1
        else:
            print(f"❌ Test {i} Failed! (Role: {test.get('title', 'Unknown')})")
            print(f"   Missing    : {set(expected) - set(result)}")
            print(f"   Unexpected : {set(result) - set(expected)}")
            print("-" * 50)
            
    print(f"\nSummary: {passed}/{total} tests passed ({(passed/total)*100:.2f}%).")

if __name__ == "__main__":
    run_large_test_suite()
