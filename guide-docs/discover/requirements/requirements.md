# Module 2: RAG over the Handbook - Requirements

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows only real rule IDs as sources. This lets the finance team verify every answer against the actual policy.

## Functional Requirements

### FR1: Split handbook into rule passages
**What:** `split_into_rules(text)` parses the cleaned handbook text into individual rule passages.

**Details:**
- Each rule starts with a heading matching `### **RULE-ID Title**` (e.g., `### **FIN-001 Meals**`)
- Extract rule_id ("FIN-001"), title ("Meals"), and text (everything from the heading's end to the next heading's start)
- Strip leading and trailing whitespace from the text
- Create full_content as `f"{rule_id} {title}\n\n{text}"` for embedding
- Return a list of dicts in handbook order

**Test:** The saved handbook splits into exactly 12 rules with valid IDs, and FIN-001's text includes "2,500" but not "FIN-003".

---

### FR2: Search handbook by semantic similarity
**What:** `search(question)` finds the TOP_K (5) handbook passages most relevant to a question.

**Details:**
- Embed the question using `embed_question()` (task type RETRIEVAL_QUERY)
- Query the Chroma collection using `open_collection()` and the collection's `query()` method
- Calculate score as 1 minus the cosine distance, clamped to [0, 1]
- Return passages best-first, each with rule_id, title, text, source (from metadata), and score

**Test:** With a fake embedder pointing at FIN-003, that rule comes first with a score > 0.99. All scores are 0 to 1, in descending order.

---

### FR3: Filter rule IDs to those actually found
**What:** `found_rule_ids(reply, passages)` returns only the rule IDs Gemini mentioned that the search actually found.

**Details:**
- Use the RULE_ID pattern (`\b[A-Z]+-\d{3}\b`) to find all IDs in the reply text
- Keep only IDs that appear in the passages list (as passage["rule_id"])
- Return them in the order the reply first mentions them (left to right, one occurrence per ID)
- If the reply mentions FIN-099 but the search only found FIN-001 and FIN-003, return only the found ones

**Test:** When the reply says "FIN-099 and FIN-001", and passages contain FIN-001 and FIN-011, return ["FIN-001"] only.

---

## Guardrails

### G1: No fabricated sources
**What must never happen:** A rule ID that the search didn't find must never appear as a citation.

**How code enforces it:** `found_rule_ids()` filters the reply's IDs against the passages list. `handler.py` builds citations only from the returned IDs. Even if Gemini invents FIN-099, it won't be shown as a source.

**Test:** Ask "What does rule FIN-099 say?" - the response has no citation for FIN-099.

---

### G2: Text boundaries are precise
**What must never happen:** One rule's text must not include the next rule's heading or content.

**How code enforces it:** `split_into_rules()` captures text only between consecutive headings using regex matching positions. Each rule's text ends exactly where the next heading starts.

**Test:** FIN-001's text does not contain "FIN-003" (the next rule's ID).

---

### G3: Scores reflect actual similarity
**What must never happen:** Made-up or unclamped similarity scores.

**How code enforces it:** Calculate score as `max(0, min(1, 1 - distance))` from Chroma's cosine distance. No estimation or hardcoding.

**Test:** All returned scores are between 0 and 1, and the best match (nearly identical vector) scores > 0.99.

---

## Testing Strategy

Each requirement is verified by:

1. **Unit tests** in `tests/test_module2.py` (locked):
   - `test_the_handbook_splits_into_its_12_rules()` → FR1
   - `test_each_rule_has_its_id_title_and_text()` → FR1, G2
   - `test_the_closest_rule_comes_first()` → FR2, G3
   - `test_passages_are_best_first_with_all_their_fields()` → FR2, G3
   - `test_only_rule_ids_the_search_found_are_kept()` → FR3, G1
   - `test_a_made_up_rule_is_never_shown_as_a_source()` → FR3, G1

2. **Integration tests** via CLI:
   - `uv run build_index.py` ends with "Rules indexed: 12" → FR1
   - `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 → FR2, FR3
   - `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099 → G1

3. **System check:**
   - `uv run check.py` passes all lines → entire system integrated

---

## Out of Scope

- Changing the embedding model or distance metric (cosine is given)
- Changing how passages are stored in Chroma (the structure is set by `build_index.py`)
- Adding re-ranking, query expansion, or hybrid search
- Handling multiple handbook versions or updates (single static index)
- Supporting images or non-text handbook content
