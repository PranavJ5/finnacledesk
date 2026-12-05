# Module 2: Execution Plan

## Files to Change

### 1. `build_index.py`
**Function:** `split_into_rules(text)`

**Current state:** Raises `NotImplementedError`

**Changes:**
- Use `RULE_ID_PATTERN` to find all rule headings in the text
- For each match, extract rule_id (group 1) and title (group 2)
- Find the text between this heading and the next heading (or end of text)
- Strip leading/trailing whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Why:** This parses the handbook into passages that can be embedded and stored in Chroma.

---

### 2. `handbook_search.py`
**Function:** `search(question)`

**Current state:** Raises `NotImplementedError`

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with `query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract the results: ids, distances, metadatas
- For each result, calculate score as `max(0, min(1, 1 - distance))`
- Build passage dicts with rule_id, title, text, source from metadata, plus score
- Return the list (already best-first from Chroma)

**Why:** This finds relevant handbook passages using semantic search.

---

### 3. `handbook_search.py`
**Function:** `found_rule_ids(reply, passages)`

**Current state:** Raises `NotImplementedError`

**Changes:**
- Extract all rule IDs that appear in passages: `passage_ids = {p["rule_id"] for p in passages}`
- Find all rule ID matches in the reply using `RULE_ID.findall(reply)`
- Filter to keep only IDs that are in passage_ids
- Preserve order of first occurrence (use a list to track seen IDs)
- Return the filtered list

**Why:** This prevents made-up rule IDs from appearing as sources.

---

## Tests to Write

No new test files needed - the locked tests in `tests/test_module2.py` cover all requirements:
- `test_the_handbook_splits_into_its_12_rules()` - tests `split_into_rules()`
- `test_each_rule_has_its_id_title_and_text()` - tests boundaries and structure
- `test_the_closest_rule_comes_first()` - tests `search()` ordering
- `test_passages_are_best_first_with_all_their_fields()` - tests `search()` output
- `test_only_rule_ids_the_search_found_are_kept()` - tests `found_rule_ids()`
- `test_a_made_up_rule_is_never_shown_as_a_source()` - tests end-to-end filtering

---

## What We Will NOT Do

- Change the given helpers: `open_collection()`, `embed_question()`, embedding logic, or Chroma storage
- Modify `handler.py`, `main.py`, `ui/`, or the locked test file
- Add new dependencies or change `chromadb` version from 1.5.9
- Implement query expansion, re-ranking, or hybrid search
- Change the distance metric from cosine
- Add caching or optimization beyond the basic implementation

---

## Implementation Order

1. **`split_into_rules()`** - Parse the handbook text into rule passages
2. **`search()`** - Query Chroma and return scored passages
3. **`found_rule_ids()`** - Filter rule IDs against search results
4. Run tests after all three functions are complete
5. Build the index and test via CLI

This order follows the data flow: first prepare passages, then search them, then filter the results.
