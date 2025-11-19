# scripts/create_sample_outputs.py
import os, time, json, secrets
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
IMAGES = os.path.join(ROOT, "outputs", "images")
THUMBS = os.path.join(ROOT, "outputs", "thumbs")
META = os.path.join(ROOT, "outputs", "metadata")
EXPORTS = os.path.join(ROOT, "outputs", "exports")

for d in (IMAGES, THUMBS, META, EXPORTS):
    os.makedirs(d, exist_ok=True)


def get_text_size(draw, text, font):
    """Compatible text size for all Pillow versions."""
    try:
        # New Pillow versions
        bbox = draw.textbbox((0, 0), text, font=font)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
    except:
        # Older Pillow
        w, h = draw.textsize(text, font=font)
    return w, h


def make_png(path, text="Sample", size=(512,512), bg=(30,144,255)):
    im = Image.new("RGB", size, bg)
    draw = ImageDraw.Draw(im)

    try:
        font = ImageFont.truetype("arial.ttf", 36)
    except:
        font = ImageFont.load_default()

    w, h = get_text_size(draw, text, font)
    draw.text(((size[0]-w)/2, (size[1]-h)/2), text, fill=(255,255,255), font=font)
    
    im.save(path, format="PNG")
    return path


def make_thumb(src_path, thumb_path, maxsize=(256,256)):
    im = Image.open(src_path)
    im.thumbnail(maxsize)
    im.convert("RGB").save(thumb_path, format="JPEG", quality=85)
    return thumb_path


def write_meta(base, filename, thumbname, prompt, params):
    ts = int(time.time()*1000)
    meta = {
        "filename": filename,
        "public_url": f"/outputs/images/{filename}",
        "thumbnail_url": f"/outputs/thumbs/{thumbname}",
        "prompt": prompt,
        "negative_prompt": params.get("negative_prompt"),
        "model_id": params.get("model_id", "demo/model"),
        "params": params,
        "timestamp": ts,
        "watermarked": False,
        "uploader": None
    }
    meta_path = os.path.join(META, base + ".json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
    return meta_path


# Make two sample images
for i, seed in enumerate(("ab12cd", "bf8920")):
    ts = str(int(time.time()*1000))
    base = f"sd_{ts}_{seed}"
    filename = base + ".png"
    thumbname = base + ".jpg"

    image_path = os.path.join(IMAGES, filename)
    thumb_path = os.path.join(THUMBS, thumbname)

    prompt = f"Sample generated image {i + 1}"
    params = {
        "height": 512,
        "width": 512,
        "num_inference_steps": 25,
        "guidance_scale": 7.5,
        "seed": 12345 + i
    }

    make_png(image_path, text=f"Sample {i+1}")
    make_thumb(image_path, thumb_path)
    write_meta(base, filename, thumbname, prompt, params)

    time.sleep(0.01)  # ensure different timestamps

print("Created sample files in outputs/images, outputs/thumbs, outputs/metadata.")
