from src.application.hybrid_extractor import HybridSkillExtractor

def run_tests():
    extractor = HybridSkillExtractor(fuzzy_threshold=85.0)
    
    test_cases = [
        # REGEX EXACT MATCHES
        ("We are looking for Python developers", ["Python"]),
        ("Must know C++ and C#", ["C++/C#"]),
        ("Experience with R programming is a plus", ["R Language"]),
        ("API development using REST API", ["API Development"]),
        
        # FUZZY MATCHES (TYPOS & SLIGHT VARIATIONS)
        ("Proficient in Pyhton scripting", ["Python"]),
        ("Hands on with Tensorflow and Keras", ["TensorFlow/Keras"]), # Tensorflow vs TensorFlow
        ("Need to execute SQL Quereis", ["SQL"]), # Quereis typo
        ("Data visualization using Matplotib or Seabrn", ["Data Visualization"]), # Matplotib, Seabrn typo
        ("Experience with Sci-kit learn algorithms", ["Scikit-Learn"]), 
        ("Understand Natural languge processing", ["NLP"]),
        
        # ACRONYMS (SHOULD NOT FUZZY MATCH ERRORS)
        ("A great fit for this role", []), # "it" should not match Git
        ("Looking for a PR manager", []), # "PR" should not match Py or R
        ("Working with ML and DL models", ["Machine Learning", "Deep Learning"]),
        
        # BIGRAM / CONCEPT EXTRACTION
        ("Building things with large language models", ["LLM"]),
        ("Deploying apps on Amazon Web Services", ["Cloud Platform"]),
        ("Familiarity with retrieval augmented generation", ["RAG"]), # missing hyphen
        
        # MIXED / COMPLEX SENTENCES
        ("We want a data wizard who knows how to query databases using MySQL, build predictive models in sci-kit learn, and deploy them on kubernetes (K8s).", ["Kubernetes", "Machine Learning", "SQL", "Scikit-Learn"]),
        ("Data manipulation using Pandas and Numpy, data integration via ELT pipelines.", ["ETL/ELT", "Pandas/NumPy"]),
        ("Strong foundation in vector calculus and matrix decomposition.", ["Linear Algebra"]),
        ("Must know Git, GitHub, or Gitlab for version control.", ["Git"])
    ]
    
    passed = 0
    print("Running 20 Test Cases for Hybrid Extractor...\n")
    for i, (text, expected) in enumerate(test_cases, 1):
        result = extractor.extract_skills(text)
        
        # Convert to sets for order-independent comparison
        if set(result) == set(expected):
            print(f"✅ Test {i} Passed")
            passed += 1
        else:
            print(f"❌ Test {i} Failed!")
            print(f"   Text: '{text}'")
            print(f"   Expected: {expected}")
            print(f"   Got     : {result}")
            
    print(f"\nSummary: {passed}/{len(test_cases)} tests passed.")

if __name__ == "__main__":
    run_tests()
