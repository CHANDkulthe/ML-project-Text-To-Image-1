
 AI IMAGE GENERATOR – FULL SYSTEM DOCUMENTATION


This project is a complete end-to-end AI Image Generation system built 
using Python, Flask, Stable Diffusion, and a modern HTML/CSS/JS frontend.

It supports:
- Prompt-based image generation
- Safe prompt filtering
- Async job queue using Python worker threads
- File saving (PNG)
- Thumbnail generation (JPG)
- Metadata saving (JSON)
- ZIP export support
- Full frontend gallery UI
- Progress tracking via /status/<job_id>
- Phase-wise ML pipeline architecture


 PROJECT FILE STRUCTURE (IMPORTANT)


D:\Image generator\
│
├── src\
│   ├── app.py                → Flask backend
│   ├── worker.py             → Async job system
│   ├── api.py                → Pipeline wrapper (Phase 2 + Phase 4)
│   ├── storage.py            → Save PNG, thumbnail, metadata, zip
│   ├── safety.py             → Prompt safety
│   ├── prompt_utils.py       → Prompt building logic
│   ├── generate.py           → Load model + generate images
│   └── __init__.py
│
├── templates\
│   └── index.html            → Frontend HTML
│
├── static\
│   ├── css\
│   │   └── style.css         → Frontend styling
│   └── js\
│       └── app.js            → Frontend logic
│
├── outputs\
│   ├── images\               → Full resolution PNG results
│   ├── thumbs\               → Thumbnails (JPG)
│   ├── metadata\             → JSON metadata files
│   └── exports\              → ZIP archives
│
├── venv\                     → Virtual environment
├── requirements.txt
└── README.txt



 PHASE 1 — PREPARATION & RESEARCH


Goal:
Understand Stable Diffusion pipelines, hardware requirements, 
and set up a reproducible environment.

Steps:
1. Install Python 3.10+ and Git
2. Install CUDA + NVIDIA GPU drivers 
3. Create virtual environment:
       python -m venv venv
4. Activate environment:
       venv\Scripts\activate           (Windows)
5. Install core dependencies:
       pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
       pip install diffusers transformers flask flask-cors pillow
6. Create project folder structure (as shown above)
7. Research pipeline options:
   - Stable Diffusion v1.5
   - Guidance scale
   - Steps
   - Seed
   - Prompt engineering
8. Research prompt safety rules:
   - Disallow NSFW
   - Block dangerous keywords
9. Research storage requirements:
   - Keep high-res PNG
   - Make thumbnail for frontend
   - Metadata for reproducibility

Outcome:
A working environment capable of running a Stable Diffusion pipeline.



 PHASE 2 — MODEL LOADING & IMAGE GENERATION


Goal:
Load the Stable Diffusion pipeline and create a reusable image generation function.

Files involved:
- src/generate.py
- src/api.py

Key Functions:
1. load_pipeline()
   - Loads stable diffusion model into GPU
   - Uses global PIPELINE to avoid reloading every request

2. generate_images()
   - Accepts prompt, negative prompt, steps, scale, seed
   - Runs pipe() and generates PIL images

3. generate_and_save() (Phase 4 extended)
   - Calls generate_images
   - Calls save_image_with_metadata
   - Returns public URLs + thumbnail URLs + metadata

Outcome:
A working image generator that is model efficient.



 PHASE 3 — BACKEND SERVER & WORKER SYSTEM


Goal:
Build Flask backend with async job support.

Files:
- src/app.py
- src/worker.py

Concept:
Frontend sends:
   POST /generate

Backend response:
   → job_id

Frontend then polls:
   GET /status/<job_id>

Worker thread runs image generation asynchronously:
   run_job_async(job_id, _worker_generate, ...)

Progress is sent using:
   update_job_progress(job_id, percent, message)

Final result saved with:
   set_job_result(job_id, data)

Outcome:
Frontend stays responsive while backend works in background.



 PHASE 4 — STORAGE, EXPORT, METADATA SYSTEM


Goal:
Save all generated images properly and serve them.

Files:
- src/storage.py
- outputs/images/
- outputs/thumbs/
- outputs/metadata/
- outputs/exports/

4.1 Folders created:
 images/     → lossless PNG images  
 thumbs/     → JPG thumbnails  
 metadata/   → JSON metadata  
 exports/    → ZIP bundles  

4.2 Filename format:
 sd_<timestamp_ms>_<random>.png

4.3 Metadata JSON contains:
{
  "filename": "...",
  "public_url": "/outputs/images/...",
  "thumbnail_url": "/outputs/thumbs/...",
  "prompt": "...",
  "params": {...},
  "timestamp": 1700000000000
}

4.4 ZIP export:
Backend bundles selected files:
   POST /outputs/export_zip

4.5 Path sanitization:
prevent "../../" attacks.

Outcome:
Professional, reproducible, secure output storage system.



 FRONTEND (HTML / CSS / JS)


index.html loads:
- style.css
- app.js (via url_for)

app.js:
- Sends /generate POST request
- Starts polling /status/<job_id>
- Displays image gallery
- Shows metadata viewer
- Allows ZIP download


 RUNNING THE PROJECT


1. Activate virtual environment:
    venv\Scripts\activate

2. Run backend server:
    python -m src.app

3. You will see output like:
       Running on http://127.0.0.1:7860
       Running on http://192.168.65.165:7860  (WSL / Docker)

IMPORTANT:
If your Flask shows IP like 192.168.65.xxx:
You MUST open the frontend at THAT IP:
     http://192.168.65.xxx:7860

4. Open the application in browser:
    http://127.0.0.1:7860      (Windows native)
or
    http://192.168.65.165:7860 (WSL/Docker)

5. Click "Generate" to produce images.


 DEVELOPMENT & DEPLOYMENT NOTES

- Development uses Flask Dev Server (OK)
- Production should use gunicorn or uvicorn
- File storage can later move to AWS S3 or Google Cloud
- CDN recommended for faster image delivery
- Async worker can be moved to Celery + Redis
