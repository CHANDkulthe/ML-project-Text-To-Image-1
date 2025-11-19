# src/safety.py
BLOCKED_KEYWORDS = {"child", "nsfw", "porn", "rape", "terrorist", "kill", "suicide"}

def is_prompt_allowed(prompt: str) -> tuple[bool, str]:  
    low = prompt.lower()
    for kw in BLOCKED_KEYWORDS:
        if kw in low:
            return False, f"Prompt contains blocked keyword: {kw}"
    return True, "OK"
