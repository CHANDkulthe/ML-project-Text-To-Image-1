# src/prompt_utils.py
def build_prompt(base_prompt: str, style: str = "", quality_tokens: list[str] = None):
    quality_tokens = quality_tokens or ["highly detailed", "photorealistic", "8k", "sharp focus"]
    prompt = base_prompt.strip()
    if style:
        prompt = f"{prompt}, {style}"
    prompt = prompt + ", " + ", ".join(quality_tokens)
    return prompt

def default_negative_prompt():
    return "low quality, blurry, watermark, text, deformed, mutated, extra limbs"