# Troubleshooting Experience: Hybrid Skill Extractor

During the development of the Hybrid Skill Extractor for the job market analysis tool, we continuously refined the extraction logic using a comprehensive 100-case test suite. Here are the major insights and roadblocks we faced, and how we resolved them:

## 1. The Pitfalls of Naive Fuzzy Matching on N-Grams
**Issue:** We initially used `fuzz.ratio` and `fuzz.token_sort_ratio` blindly across all unigrams, bigrams, and trigrams. This caused massive false positives (e.g., "apps on amazon web services" matching "api development").
**Solution:** We restricted `fuzz.ratio` to single words against single-word aliases. For multi-word skills (n-grams), we returned to `token_sort_ratio`, but strictly enforced that the length of the string matched the skill alias closely `abs(len(candidate) - len(match_str)) <= 6`.

## 2. Inadequate Word Boundary Rules for Symbols (C++, C#)
**Issue:** `\b` word boundaries in Regex work by checking if a word character `\w` is next to a non-word character `\W`. This broke for skills like `C++` or `C#` because `+` and `#` are non-word characters. When followed by a comma (e.g. `C++, `), the engine didn't see a `\b` boundary.
**Attempt 1:** We tried using `(?:^|\W)c\+\+(?:\W|$)` to explicitly check for whitespace or punctuation.
**Attempt 1 Failure:** This consumed the surrounding punctuation. If the text was `C++, C#`, the comma was consumed by the `C++` match, making the next check for `C#` fail because the comma it relied on was already part of the previous match!
**Solution:** We switched to **Zero-Width Lookarounds**: `(?<=\W|^)c\+\+(?=\W|$)`. This asserts the boundary without consuming the characters, allowing overlapping adjacent word boundaries.

## 3. False Positives from Overly Broad Taxonomy Aliases
**Issue:** Even exact regex matches were failing several times (e.g., "Amazon Web Services" triggering "API Development", or "Distributed Database" triggering "Spark MLlib").
**Solution:** The issue wasn't the code, it was the taxonomy definition itself! We had overly generic aliases like `"web services"` mapped to `API Development`, and `"distributed machine learning"` mapped to `Spark MLlib`. Pruning the `SKILL_TAXONOMY` of these broad terms resolved entire blocks of failing tests organically.

## 4. Job Title Bleed-Over
**Issue:** Job titles like "Machine Learning Engineer" conceptually contain the skill "Machine Learning", but generating a skill match purely from the job title isn't helpful for extraction. 
**Solution:** We implemented an exclusion logic that checks the original text immediately following a match (up to 20 characters) for job suffixes like "engineer", "specialist", "expert", etc. If found, the match is discarded. Initially, we applied this check to the fuzzy n-gram slice, but that failed because the slice didn't contain the suffix. We updated it to find the index of the n-gram in the full original text and look ahead, which worked perfectly.

## 5. Overlapping Aliases (Apache Spark vs Spark MLlib)
**Issue:** Pass 1 leverages exact regex matches. Because "Apache Spark" had "spark" as an alias, and "Spark MLlib" had "spark mllib", a text containing "Spark MLlib" would accurately trigger both skills because "spark" is a substring. 
**Solution:** Rather than making complex negative lookaheads in the generic regular expressions (which often hit compiler limitations in Python's `re` module), we built a small domain-specific post-processing block at the end of the extraction logic. If both skills are identified, we check the text to see if the word "spark" is *only* ever followed by "mllib". If so, we discard "Apache Spark" to prevent the false positive. This simple heuristics approach cleanly closed out our final 7 failing tests and bumped the suite to 100%.
