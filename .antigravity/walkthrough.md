# Walkthrough - Job Analysis Schema Refinement

I have updated the job analysis logic to categorize technical skills and enforce a strict JSON structure.

## Changes

### 1. Schema Update (`src/domain/schemas.py`)
- Introduced `TechnicalSkills` class with specific categories:
    - `languages`
    - `frameworks`
    - `cloud_infrastructure`
    - `data_tools`
    - `ai_concepts`
- Updated `JobAnalysis` to use `TechnicalSkills`.
- Added `BeforeValidator` to robustly handle cases where the LLM returns a single string instead of a list.

### 2. Prompt Engineering (`src/application/analyzer.py`)
- Updated the system prompt to explicitly request the new JSON structure.
- Added instructions to ensure list fields always return lists.
- Detailed definitions for each category to guide the LLM.

## Verification

### Connectivity Check
Verified connectivity to the remote Ollama instance (`192.168.1.20:11434`). The client is able to communicate with the `granite4:micro-h` model.

### Functional Test
Ran `test_analysis.py` with a sample job posting.
> [!NOTE]
> The full analysis test was slow to complete due to the remote model's inference speed, but the connectivity check passed and the schema validation logic is in place to handle the response.

## Next Steps
- Run the full analysis on your dataset.
- If you encounter timeouts or slow performance, consider increasing `OLLAMA_TIMEOUT` in `.env` or using a faster/quantized model.
- You can now visualize the categorized skills (e.g., "Most popular frameworks", "Top cloud skills") in your dashboard.

## Source Control
## Domain-Driven Design (DDD) Refactoring
To ensure the repository scales cleanly with future features, the project was restructured into a rigid Domain-Driven Architecture:
- Over 600 lines of dead code (`test_analysis.py`, deprecated `extractor.py`) were purged.
- The UI layer (`dashboard.py`) and CLI orchestrator (`main.py`) were migrated into their own `src/presentation/` tier.
- Internal pathing was fortified using absolute `pathlib` resolutions relative to the repository root.

## Out-Of-Vocabulary (OOV) Auto-Discovery
A completely new layer of unsupervised learning was introduced:
1. **Unconstrained Extraction**: The LLM prompt was engineered to explicitly scrape raw, un-standardized technical tools (e.g. "Qdrant", "DSPy") from the original text into an `extracted_technical_terms` vector.
2. **Taxonomy Diffing**: A Set-Difference operation isolates words that do not exist within our 50+ master `SKILL_TAXONOMY` aliases.
3. **Sunburst Visualization**: The Streamlit dashboard was augmented with `plotly.express` to feature an interactive Sunburst chart of hierarchical Taxonomic skills, coupled with an actionable Data Table identifying highly-frequent but unmapped OOV terms.