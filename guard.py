"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Step 2: Define the employee ID pattern
EMPLOYEE_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Step 3: Extract all employee IDs from text
    found_ids = EMPLOYEE_ID_PATTERN.findall(text)
    
    if not found_ids:
        # No IDs found, message is safe
        return None
    
    # Step 4: Get the asker's ID digits for comparison
    asker_digits = asker_id[1:].lower()  # "012" from "E012"
    
    # Step 5: Check each found ID
    for found_id in found_ids:
        id_digits = found_id[1:].lower()  # "012" from "E012" or "e012"
        if id_digits != asker_digits:
            # Step 6: Return refusal for non-matching ID
            return {
                "title": "Access denied",
                "reason": "You can only view your own information. For other employees' data, contact the Finance team."
            }
    
    # All found IDs match the asker's ID
    return None
