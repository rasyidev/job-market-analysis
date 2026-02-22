# Job Analysis Schema Refinement

- [ ] Analyze current schema and extraction results <!-- id: 0 -->
- [x] Propose categorization strategies to the user <!-- id: 1 -->
- [x] Update `JobAnalysis` schema in `src/domain/schemas.py` <!-- id: 2 -->
- [x] Update `JobAnalyzer` prompt in `src/application/analyzer.py` to support new schema <!-- id: 3 -->
- [x] detailed prompt engineering to ensure consistent JSON output <!-- id: 4 -->
- [x] Test with existing data/examples (Partial verification due to slow LLM) <!-- id: 5 -->
- [ ] Verify visualization compatibility (if applicable, though user mentioned visualization is hard *currently*) <!-- id: 6 -->
- [x] Commit changes with best practice message <!-- id: 7 -->

# Regex-Based Skill Extraction
- [x] Create `taxonomy.py` with the standardized skill taxonomy JSON <!-- id: 8 -->
- [x] Implement Regex-based Skill Extractor using word boundaries <!-- id: 9 -->
- [x] Implement Hybrid Extractor (Regex + Rapidfuzz) for typo handling <!-- id: 10 -->
- [x] Create 20 test cases for the Hybrid Extractor <!-- id: 11 -->
- [x] Test the Hybrid Extractor output against the test cases <!-- id: 12 -->
- [ ] Create 100 additional test cases based on real job postings from the internet <!-- id: 13 -->
- [ ] Ensure extractor maintains high accuracy over 120 total test cases <!-- id: 14 -->
