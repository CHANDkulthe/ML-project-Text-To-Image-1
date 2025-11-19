# src/api.py

from src.storage import save_image_with_metadata
from .generate import load_pipeline, generate_images
from .prompt_utils import build_prompt, default_negative_prompt
from .safety import is_prompt_allowed

PIPELINE = None


def init_pipeline():
    global PIPELINE
    if PIPELINE is None:
        PIPELINE = load_pipeline()
    return PIPELINE


def generate_and_save(base_prompt, style, params):
    # Safety check
    allowed, msg = is_prompt_allowed(base_prompt)
    if not allowed:
        return {"error": msg}

    pipe = init_pipeline()

    # Build final prompt
    prompt = build_prompt(base_prompt, style, params.get("quality_tokens"))
    negative = params.get("negative_prompt") or default_negative_prompt()

    # Generate images list (PIL images)
    images = generate_images(
        pipe,
        prompt,
        negative,
        num_images=params.get("num_images", 1),
        guidance_scale=params.get("guidance_scale", 7.5),
        num_inference_steps=params.get("num_steps", 25),
        height=params.get("height", 512),
        width=params.get("width", 512),
        seed=params.get("seed"),
    )

    saved = []

    # Save each image with metadata
    for img in images:
        item = save_image_with_metadata(
            img,
            prompt,
            params,
            prefix="sd",
            watermark=True,
            create_thumbnail=True,
        )

        # append full structured output
        saved.append({
            "image_path": item["image_path"],       # filesystem path
            "url": item["public_url"],              # public served URL
            "thumbnail_url": item["thumbnail_url"], # smaller preview
            "meta": item["meta"]                    # metadata object
        })

    return {"results": saved}
