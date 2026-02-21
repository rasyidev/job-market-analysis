# Architectural Decisions - Job Market Analysis Tool

## 1. Skill Categorization Strategy
**Date:** 2026-02-18
**Context:** Initial job analysis output was a flat list of strings, making visualization and structured analysis difficult.
**Decision:** 
- Refactor `JobAnalysis` schema to categorize technical skills into:
  - Languages (e.g., Python, SQL)
  - Frameworks (e.g., React, Django)
  - Cloud Infrastructure (e.g., AWS, Docker)
  - Data Tools (e.g., Pandas, Tableau)
  - AI Concepts (e.g., LLMs, RAG)
- Keep Soft Skills separated.
**Rationale:** Enables more granular dashboard filtering (e.g., "Show me jobs requiring Python" vs "Show me jobs needing AWS").

## 2. Robust LLM Output Parsing
**Date:** 2026-02-18
**Context:** LLMs (especially smaller models like `granite4:micro-h`) inconsistently return single strings instead of lists for array fields.
**Decision:** 
- Implement a `BeforeValidator` in Pydantic schema (`ensure_list`) to automatically convert single string outputs into single-item lists.
**Rationale:** Prevents `ValidationError` and increases pipeline reliability without requiring perfect JSON adherence from the model.

## 3. Remote LLM Infrastructure
**Date:** 2026-02-18
**Context:** Running inference on local machine.
**Decision:** 
- Configure application to connect to a remote Ollama instance (`192.168.1.20`) via `.env` configuration.
- Use `granite4:micro-h` model.
**Rationale:** Offload inference computation to dedicated hardware/server.

## 4. Prompt Engineering for JSON Structure
**Date:** 2026-02-18
**Context:** Need strict JSON output for the application to function.
**Decision:**
- Use a detailed system prompt with explicit JSON schema definition.
- Explicitly forbid markdown formatting.
- Provide definitions for each skill category within the prompt to guide the LLM's classification logic.
**Rationale:** significantly improves the quality and structural integrity of the extracted data.

## 5. Skill Extraction Matching Strategy
**Date:** 2026-02-22
**Context:** Need a fast and reliable way to map skills from job descriptions to a standardized taxonomy Master Data.
**Decision:**
- Implement a Hybrid Matching Pipeline but focus initially on Level 1 (Regex & Keyword Match).
- Use `re` with word boundaries `\b` to find explicit skill mentions based on predefined `aliases`.
- Defer LLM-Based Extraction (Level 4) for future development to handle implicit or complex textual contexts.
**Rationale:** Level 1 provides high speed and 100% accuracy for known explicit terms, which solves a large chunk of the extraction problem immediately without the computational overhead of LLMs.
