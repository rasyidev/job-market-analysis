# Implementation Plan - Skill Categorization Refinement

## Goal Description
Refactor the parsing logic and data schema to categorize job requirements (e.g., Tech Stack, Soft Skills, Experience) instead of a flat list of strings. This will improve visualization and analysis capabilities.

## User Review Required
- [ ] **Categorization Taxonomy**: Need to agree on the specific categories (e.g., Languages, Frameworks, Cloud, Soft Skills).
- [ ] **Schema Structure**: Decide between nested objects or tagged lists.

## Proposed Changes

### Domain Layer
#### [MODIFY] [schemas.py](file:///Users/rasyidev/Documents/rasyidevcode/job-market-analysis/src/domain/schemas.py)
- Update `JobAnalysis` Pydantic model to include structured fields.
- Potential new structure:
    ```python
    class SkillCategory(BaseModel):
        languages: List[str]
        frameworks: List[str]
        tools: List[str]
        concepts: List[str]
        soft_skills: List[str]

    class JobAnalysis(BaseModel):
        seniority_level: str
        technical_skills: SkillCategory
        experience_requirements: List[str]
        education: List[str]
        # ...
    ```

### Application Layer
#### [MODIFY] [analyzer.py](file:///Users/rasyidev/Documents/rasyidevcode/job-market-analysis/src/application/analyzer.py)
- Update the prompt to strictly enforce the new JSON structure.
- Add few-shot examples if necessary to guide the LLM.

## Verification Plan
### Automated Tests
- Run the analyzer against `analyzed_jobs.jsonl` (re-process or test new items).
- Validate that the output parses correctly into the new Pydantic schema.

### Manual Verification
- Check the generated JSON for correctness and granularity of categories.
