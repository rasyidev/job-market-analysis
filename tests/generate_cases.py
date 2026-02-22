import json
import random

# Core lists to mix and match for synthetic but realistic test cases
job_titles = ["Data Scientist", "Machine Learning Engineer", "Data Engineer", "AI Researcher", "BI Analyst", "Analytics Engineer", "Cloud Architect", "NLP Engineer", "Computer Vision Specialist", "Data Visualization Expert", "Backend Developer", "Algorithm Engineer"]
companies = ["TechFlow", "DataCorp", "AI Solutions", "Insight Inc", "CloudNet", "Future Labs", "Metrics Corp", "NextGen Systems", "DataWorks", "Visionary Tech"]

# Skill mapping to inject and expect
skill_pools = {
    "Programming & Core": [
        ("Python", "Python"), ("R", "R Language"), ("SQL", "SQL"), ("Java", "Java/Scala"), ("Scala", "Java/Scala"), ("C++", "C++/C#"), ("C#", "C++/C#"), ("Git", "Git"), ("API development", "API Development"), ("REST API", "API Development")
    ],
    "Data Science & ML": [
        ("Machine Learning", "Machine Learning"), ("Deep Learning", "Deep Learning"), ("NLP", "NLP"), ("Natural Language Processing", "NLP"), ("Computer vision", "Computer Vision"), ("Reinforcement learning", "Reinforcement Learning"), ("predictive modeling", "Machine Learning"), ("supervised learning", "Supervised Learning"), ("clustering", "Unsupervised Learning")
    ],
    "Tools & Frameworks": [
        ("Scikit-Learn", "Scikit-Learn"), ("TensorFlow", "TensorFlow/Keras"), ("Keras", "TensorFlow/Keras"), ("PyTorch", "PyTorch"), ("Pandas", "Pandas/NumPy"), ("Numpy", "Pandas/NumPy"), ("Spark MLlib", "Spark MLlib")
    ],
    "Data Engineering": [
        ("ETL", "ETL/ELT"), ("data pipelines", "ETL/ELT"), ("Apache Spark", "Apache Spark"), ("Hadoop", "Hadoop Ecosystem"), ("Snowflake", "Data Warehousing"), ("BigQuery", "Data Warehousing"), ("NoSQL", "NoSQL"), ("MongoDB", "NoSQL"), ("Kafka", "Stream Processing")
    ],
    "Ops & GenAI": [
        ("Docker", "Docker"), ("Kubernetes", "Kubernetes"), ("CI/CD", "CI/CD"), ("AWS", "Cloud Platform"), ("Terraform", "Infrastructure as Code"), ("LLMs", "LLM"), ("Generative AI", "Generative AI"), ("Prompt Engineering", "Prompt Engineering"), ("Pinecone", "Vector Database"), ("RAG", "RAG"), ("LangChain", "LangChain"), ("LlamaIndex", "LlamaIndex")
    ]
}

templates = [
    "We are seeking a {title} at {company} to build scalable systems. You need strong proficiency in {s1_text} and {s2_text}. Experience with {s3_text} and {s4_text} is highly desirable.",
    "Join {company} as a {title}. The ideal candidate has deep expertise in {s1_text}, {s2_text}, and {s3_text}. You will be working heavily with {s4_text} to solve complex problems.",
    "Looking for an experienced {title}. Requirements: {s1_text} development, managing infrastructure with {s2_text}, and building models using {s3_text}. Familiarity with {s4_text} is a plus.",
    "{company} is hiring! As a {title}, you will leverage {s1_text} alongside {s2_text} to optimize our workflows. Must have hands-on experience in {s3_text} and {s4_text}.",
    "Are you a {title} passionate about data? We need your skills in {s1_text} and {s2_text}. You will design architectures utilizing {s3_text} and deploy them using {s4_text}."
]

def generate_cases(num_cases=90):
    cases = []
    for _ in range(num_cases):
        template = random.choice(templates)
        
        # Pick 4 random skills from different categories to ensure variety
        categories = list(skill_pools.keys())
        random.shuffle(categories)
        
        s1 = random.choice(skill_pools[categories[0]])
        s2 = random.choice(skill_pools[categories[1]])
        s3 = random.choice(skill_pools[categories[2]])
        s4 = random.choice(skill_pools[categories[3]])
        
        # Introduce occasional typos or alternate casings to test fuzziness
        s2_text = s2[0].lower() if random.random() > 0.5 else s2[0]
        s3_text = s3[0] + ("s" if random.random() > 0.8 and len(s3[0]) > 3 else "") # Adding plural typos rarely
        
        desc = template.format(
            title=random.choice(job_titles),
            company=random.choice(companies),
            s1_text=s1[0],
            s2_text=s2_text,
            s3_text=s3_text,
            s4_text=s4[0]
        )
        
        # Expected skills are unique sets
        expected = list(set([s1[1], s2[1], s3[1], s4[1]]))
        
        cases.append({
            "title": random.choice(job_titles), # just for meta
            "company": random.choice(companies),
            "description": desc,
            "expected_skills": expected
        })
    return cases

if __name__ == "__main__":
    try:
        with open('tests/data/job_postings.json', 'r') as f:
            existing_cases = json.load(f)
    except Exception:
        existing_cases = []
        
    new_cases = generate_cases(90)
    all_cases = existing_cases + new_cases
    
    with open('tests/data/job_postings.json', 'w') as f:
        json.dump(all_cases, f, indent=4)
        
    print(f"Generated {len(new_cases)} cases. Total cases now: {len(all_cases)}")
