# src/generate.py
import torch
from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler
from PIL import Image
import time
import os
import json
from typing import List, Dict

MODEL_ID = "runwayml/stable-diffusion-v1-5"
CACHE_DIR = os.path.join(os.path.dirname(__file__
                                         ), "..", "models")

def get_device():
    return "cuda" if torch.cuda.is_available() else "cpu"

def load_pipeline(model_id=MODEL_ID, device=None):
    device = device or get_device()
    pipe = StableDiffusionPipeline.from_pretrained(
        model_id,
        torch_dtype=torch.float16 if device=="cuda" else torch.float32,
        cache_dir=CACHE_DIR,
        safety_checker=None,  # we'll add our own filtering; or keep this if desired
        revision="fp16" if device=="cuda" else None,
    )
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
    pipe = pipe.to(device)
    pipe.enable_attention_slicing()
    return pipe

def generate_images(pipe, prompt: str, negative_prompt: str = None,
                    num_images:int=1, guidance_scale:float=7.5,
                    num_inference_steps:int=25, height=512, width=512,
                    seed: int = None):
    device = next(pipe.parameters()).device if hasattr(pipe, 'parameters') else get_device()
    generator = torch.Generator(device=device).manual_seed(seed) if seed is not None else None

    results = []
    for i in range(num_images):
        out = pipe(
            prompt,
            negative_prompt=negative_prompt,
            guidance_scale=guidance_scale,
            num_inference_steps=num_inference_steps,
            height=height, width=width,
            generator=generator
        )
        image = out.images[0]
        results.append(image)
    return results

def save_image_with_metadata(image: Image.Image, prompt: str, params: Dict, out_dir="outputs"):
    os.makedirs(out_dir, exist_ok=True)
    timestamp = int(time.time())
    filename = f"image_{timestamp}.png"
    path = os.path.join(out_dir, filename)
    image.save(path)
    meta = {
        "prompt": prompt,
        "params": params,
        "timestamp": timestamp,
        "filename": filename
    }
    meta_path = os.path.join(out_dir, filename.replace(".png", ".json"))
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    return path, meta_path
