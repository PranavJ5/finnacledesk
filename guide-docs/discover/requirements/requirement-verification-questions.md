# Module 2: Requirement Verification Questions

Before writing the requirements, I need to clarify a few design decisions with you.

---

## Question 1: Text extraction boundaries
When splitting rules, what should happen with the paragraph text between a rule's heading and its content?

**Options:**
A. Include the paragraph immediately after the heading as part of the rule text
B. Skip any paragraph before the first list or sub-heading
C. Include everything from the heading's newline until the next heading (recommended)
D. Other (please describe)

**Recommended:** Option C
**Reason:** The docstring says "from the end of its heading to the start of the next heading", which means all text between headings, maintaining completeness.

**[Answer]:** C

---

## Question 2: Whitespace handling in rule text
How should we handle leading/trailing whitespace in the extracted rule text?

**Options:**
A. Keep all whitespace exactly as in the source
B. Strip leading and trailing whitespace only (recommended)
C. Normalize all whitespace (collapse multiple spaces)
D. Other (please describe)

**Recommended:** Option B
**Reason:** The docstring says "with spaces trimmed", which typically means `.strip()` to remove leading/trailing whitespace while preserving internal formatting.

**[Answer]:** B

---

## Question 3: Score boundary enforcement
When calculating similarity scores (1 - cosine_distance), what should happen if the result falls outside [0, 1]?

**Options:**
A. Let it be (trust Chroma always returns valid distances)
B. Clamp to [0, 1] using max(0, min(1, score)) (recommended)
C. Raise an error if out of bounds
D. Other (please describe)

**Recommended:** Option B
**Reason:** The requirement says "kept between 0 and 1", which implies clamping for safety even though Chroma should return valid distances.

**[Answer]:** B

---

## Question 4: Rule ID extraction in found_rule_ids()
How should we find rule IDs mentioned in the reply text?

**Options:**
A. Use the given RULE_ID pattern to find all matches in the reply, then filter by what search found (recommended)
B. Search for exact rule_id strings from passages in the reply
C. Use a more lenient pattern to catch variations
D. Other (please describe)

**Recommended:** Option A
**Reason:** The RULE_ID pattern is already defined in the module (`\b[A-Z]+-\d{3}\b`), and we filter to only return IDs that appear in the passages list.

**[Answer]:** A

---

## Question 5: Order preservation in found_rule_ids()
When multiple rule IDs appear in the reply, how do we determine "the order the reply first names them"?

**Options:**
A. First occurrence in the reply text, left to right (recommended)
B. Order from the passages list (by search relevance)
C. Alphabetical order
D. Other (please describe)

**Recommended:** Option A
**Reason:** The requirement says "in the order the reply first names them", which means scanning the reply text from start to end and noting the first occurrence of each ID.

**[Answer]:** A

---

## Question 6: Handling duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "FIN-001... and later FIN-001 again"), should it appear once or multiple times in the returned list?

**Options:**
A. Return each ID only once, at its first occurrence position (recommended)
B. Return every occurrence
C. Count occurrences and sort by frequency
D. Other (please describe)

**Recommended:** Option A
**Reason:** The function returns a list of unique sources; repeating an ID doesn't make it a different source.

**[Answer]:** A

---

## Assumptions

Based on the code I've read, I'm making these assumptions:

1. **Handbook structure is consistent:** Each rule starts with `### **RULE-ID Title**` format, as shown in the saved handbook.

2. **Chroma query returns distances:** The `query()` method returns distances in the result, which we subtract from 1 to get similarity scores.

3. **TOP_K is enforced by Chroma:** We pass `n_results=TOP_K` to the query and Chroma returns at most that many results.

4. **Empty results are possible:** If the index is empty or query fails, we should handle empty result lists gracefully.

5. **The RULE_ID pattern is authoritative:** We use `handbook_search.RULE_ID` for finding IDs in the reply, not inventing a new pattern.

6. **Metadata fields match test expectations:** The test shows passages have `rule_id`, `title`, `text`, and `source` fields in metadata.

Do these assumptions align with your understanding?

**[Answer]:** Yes
