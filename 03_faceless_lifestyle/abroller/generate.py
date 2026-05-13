import os
import sys
import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

import fal_client
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "../../.env"))

os.environ["FAL_KEY"] = os.getenv("FAL_KEY")

FOLDER = os.path.dirname(__file__)
OUT = os.path.join(FOLDER, "outputs")
os.makedirs(OUT, exist_ok=True)

PROMPT = """
Recreate the exact same video as @Video1. Replace the woman in @Video1 with the person from @Image1 — keep her face, hair and appearance exactly as shown. Keep the ab slide machine from @Image2 and @Image3. Keep everything else identical: the bedroom scene, camera movement, lighting, exercise rhythm, pacing and energy.

No text. No subtitles. No captions. No overlays.
"""


def next_version(folder, prefix):
    existing = [f for f in os.listdir(folder) if f.startswith(prefix) and f.endswith(".mp4")]
    return len(existing) + 1


def main():
    v = next_version(OUT, "abroller")
    out_file = os.path.join(OUT, f"abroller_v{v}.mp4")

    print("Uploading files to fal.ai...", flush=True)
    avatar_url = fal_client.upload_file(os.path.join(FOLDER, "avatar_fitness_auburn_v1.png"))
    print("  avatar_fitness_auburn_v1.png OK", flush=True)
    ref1_url = fal_client.upload_file(os.path.join(FOLDER, "ref1.webp"))
    print("  ref1.webp OK", flush=True)
    ref2_url = fal_client.upload_file(os.path.join(FOLDER, "ref2.webp"))
    print("  ref2.webp OK", flush=True)
    video_url = fal_client.upload_file(os.path.join(FOLDER, "ref_video_trimmed.mp4"))
    print("  ref_video_trimmed.mp4 OK", flush=True)

    print("\n=== Génération Seedance 2.0 via fal.ai (8s, 720p, 9:16) ===", flush=True)

    def on_queue_update(update):
        if isinstance(update, fal_client.InProgress):
            for log in update.logs:
                print(f"  {log['message']}", flush=True)

    result = fal_client.subscribe(
        "bytedance/seedance-2.0/reference-to-video",
        arguments={
            "prompt": PROMPT,
            "image_urls": [avatar_url, ref1_url, ref2_url],
            "video_urls": [video_url],
            "resolution": "720p",
            "duration": "8",
            "aspect_ratio": "9:16",
            "generate_audio": False,
        },
        with_logs=True,
        on_queue_update=on_queue_update,
    )

    result_url = result["video"]["url"]
    seed = result.get("seed", "N/A")
    print(f"\nSeed: {seed}", flush=True)
    print("Downloading result...", flush=True)

    r = requests.get(result_url, stream=True)
    with open(out_file, "wb") as f:
        for chunk in r.iter_content(chunk_size=8192):
            f.write(chunk)

    size = os.path.getsize(out_file)
    if size < 1000:
        print(f"Warning: output est {size} bytes — probablement modération. Vérifier vêtements/peau.")
        sys.exit(1)

    print(f"\nDONE -> {out_file} ({size // 1024}KB)", flush=True)


if __name__ == "__main__":
    main()
