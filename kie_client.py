import requests, time, os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

KIE_KEY = os.getenv("KIE_KEY")
API_BASE = "https://api.kie.ai"
UPLOAD_BASE = "https://kieai.redpandaai.co"
AUTH_HEADERS = {"Authorization": f"Bearer {KIE_KEY}", "Content-Type": "application/json"}


def upload_file(filepath, filetype="image/jpeg"):
    """Upload local file to kie.ai CDN. Returns public URL (expires after 3 days)."""
    filename = Path(filepath).name
    with open(filepath, "rb") as f:
        r = requests.post(
            f"{UPLOAD_BASE}/api/file-stream-upload",
            headers={"Authorization": f"Bearer {KIE_KEY}"},
            files={"file": (filename, f, filetype)},
            data={"uploadPath": "generations", "fileName": filename},
        )
    data = r.json()
    url = data.get("downloadUrl") or data.get("url") or data.get("fileUrl")
    if not url:
        raise RuntimeError(f"Upload failed: {data}")
    print(f"  Uploaded: {filename} → {url}", flush=True)
    return url


def generate_video(
    prompt,
    duration=8,
    aspect_ratio="9:16",
    resolution="1080p",
    first_frame_url=None,
    last_frame_url=None,
    ref_images=None,
    ref_videos=None,
    generate_audio=False,
):
    """
    Submit a Seedance 2.0 generation task to kie.ai.

    Mutually exclusive modes:
      - first_frame_url / last_frame_url  → Frames-to-Video (like Veo 3.1)
      - ref_images                         → Reference-to-Video (talking head, unboxing, faceless)
      - ref_videos                         → Video-to-Video (extend & stitch)

    Returns task_id string.
    """
    input_data = {
        "prompt": prompt,
        "duration": duration,
        "aspect_ratio": aspect_ratio,
        "resolution": resolution,
        "generate_audio": generate_audio,
    }
    if first_frame_url:
        input_data["first_frame_url"] = first_frame_url
    if last_frame_url:
        input_data["last_frame_url"] = last_frame_url
    if ref_images:
        input_data["reference_image_urls"] = ref_images
    if ref_videos:
        input_data["reference_video_urls"] = ref_videos

    payload = {"model": "bytedance/seedance-2", "input": input_data}

    r = requests.post(f"{API_BASE}/api/v1/jobs/createTask", headers=AUTH_HEADERS, json=payload)
    data = r.json()

    if data.get("code") != 200:
        raise RuntimeError(f"API error {data.get('code')}: {data.get('msg')} — {data}")

    task_id = data["data"]["taskId"]
    print(f"  Task ID: {task_id}", flush=True)
    return task_id


def poll(task_id, label="Generating", interval=30):
    """Poll task status every `interval` seconds until done. Returns result data dict."""
    success_statuses = {"succeed", "success", "generated", "completed"}
    fail_statuses = {"failed", "error"}

    while True:
        time.sleep(interval)
        r = requests.get(
            f"{API_BASE}/api/v1/jobs/getTaskDetail",
            headers=AUTH_HEADERS,
            params={"taskId": task_id},
        )
        data = r.json()
        task_data = data.get("data", {})
        status = task_data.get("status", "unknown")
        print(f"  {time.strftime('%H:%M:%S')} {label}: {status}", flush=True)

        if status in success_statuses:
            return task_data
        if status in fail_statuses:
            print(f"  Generation failed. Response: {task_data}")
            return task_data


def download(task_data, dest):
    """Download video from task result to dest path. Returns True on success."""
    url = (
        task_data.get("videoUrl")
        or task_data.get("url")
        or task_data.get("outputUrl")
        or (task_data.get("video") or {}).get("url")
        or (task_data.get("output") or {}).get("url")
    )

    if not url:
        print(f"  No video URL in response: {task_data}")
        return False

    r = requests.get(url, stream=True)
    with open(dest, "wb") as f:
        for chunk in r.iter_content(chunk_size=8192):
            f.write(chunk)

    size = os.path.getsize(dest)
    if size < 1000:
        print(f"  Warning: output is {size} bytes — likely content moderation. Check clothing/skin descriptions.")
        return False

    print(f"  Saved: {dest} ({size // 1024}KB)", flush=True)
    return True


def next_version(folder, prefix):
    """Return next available version number for output files."""
    existing = [f for f in os.listdir(folder) if f.startswith(prefix) and f.endswith(".mp4")]
    return len(existing) + 1
