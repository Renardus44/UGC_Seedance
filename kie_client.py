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
    """Poll task status every `interval` seconds until done. Returns result data dict.

    kie.ai state values: waiting → success | fail
    Result URL lives in data.resultJson (JSON string) → resultUrls[0]
    """
    while True:
        time.sleep(interval)
        r = requests.get(
            f"{API_BASE}/api/v1/jobs/recordInfo",
            headers=AUTH_HEADERS,
            params={"taskId": task_id},
        )
        data = r.json()
        task_data = data.get("data", {})
        state = task_data.get("state", "unknown")
        print(f"  {time.strftime('%H:%M:%S')} {label}: {state}", flush=True)

        if state == "success":
            return task_data
        if state == "fail":
            print(f"  Generation failed — code: {task_data.get('failCode')}, msg: {task_data.get('failMsg')}")
            return task_data


def download(task_data, dest):
    """Download video from task result to dest path. Returns True on success.

    kie.ai result structure: data.resultJson is a JSON string → {"resultUrls": ["https://..."]}
    """
    import json

    result_json_str = task_data.get("resultJson")
    if not result_json_str:
        print(f"  No resultJson in response: {task_data}")
        return False

    try:
        result = json.loads(result_json_str)
        url = result.get("resultUrls", [None])[0]
    except (json.JSONDecodeError, IndexError):
        print(f"  Could not parse resultJson: {result_json_str}")
        return False

    if not url:
        print(f"  resultUrls is empty: {result}")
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
