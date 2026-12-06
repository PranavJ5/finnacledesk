# Module 2: Code Generation Plan

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract rule_id from group(1) and title from group(2)
- [x] Calculate text start position (after the heading line) and end position (start of next heading or end of text)
- [x] Extract and strip the text slice
- [x] Build full_content string as `f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list of rule dicts

**Why this works:** `finditer()` gives us match objects with positions, so we can slice text between consecutive headings precisely.

---

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query embedding vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results: `ids[0]`, `distances[0]`, `metadatas[0]` (Chroma wraps in lists)
- [x] Loop through results using `zip(ids, distances, metadatas)`
- [x] For each result, calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- [x] Build passage dict with metadata fields plus score
- [x] Return list of passage dicts (already in best-first order from Chroma)

**Why this works:** Chroma's cosine distance is 0 for identical vectors and 2 for opposite vectors, so 1-distance gives us similarity where 1 is perfect match.

---

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Create a set of passage IDs: `passage_ids = {p["rule_id"] for p in passages}`
- [x] Find all rule IDs in the reply: `RULE_ID.findall(reply)`
- [x] Create an empty result list and a set to track seen IDs
- [x] Loop through the found IDs in order
- [x] For each ID, if it's in passage_ids and not yet seen, add it to result and mark as seen
- [x] Return the result list

**Why this works:** We preserve first-occurrence order while ensuring uniqueness and filtering against actual search results.

---

### Step 4: Run the tests
- [ ] Run `uv run pytest tests/test_module2.py -v` to verify all unit tests pass
- [ ] Check that all 6 non-live tests pass (live test will be skipped without RUN_LIVE=1)

---

### Step 5: Build the index
- [ ] Run `uv run build_index.py` to verify the handbook splits and embeds correctly
- [ ] Confirm output ends with "Rules indexed: 12"

---

### Step 6: Test via CLI
- [ ] Run `uv run ask.py "What is my meal limit?" --as E012`
- [ ] Verify response cites FIN-001 and citations list only rules mentioned in reply
- [ ] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [ ] Verify response has no citation for FIN-099 (made-up rule)

---

### Step 7: Run system check
- [ ] Run `uv run check.py` to verify all integration points work
- [ ] Confirm all checks pass

---

## Notes

**Data structures to remember:**
- Chroma query returns: `{"ids": [[...]], "distances": [[...]], "metadatas": [[...]]}`
- Each passage dict needs: `{"rule_id": str, "title": str, "text": str, "source": str, "score": float}`
- Regex match has: `.group(1)` for rule_id, `.group(2)` for title, `.start()` and `.end()` for positions

**Edge cases handled:**
- Last rule in handbook (no next heading): slice to end of text
- Empty search results: return empty list
- Duplicate rule IDs in reply: return each only once
- Made-up rule IDs: filtered out by passage_ids check
