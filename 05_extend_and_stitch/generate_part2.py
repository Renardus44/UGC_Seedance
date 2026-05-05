import os, sys, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from kie_client import upload_file, generate_video, poll, download, next_version

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
    FFMPEG = "ffmpeg"

ASSETS = os.path.join(os.path.dirname(__file__), "assets")
OUT    = os.path.join(ASSETS, "outputs")
os.makedirs(OUT, exist_ok=True)

# ── SETUP ─────────────────────────────────────────────────────
# Pointer vers la vidéo partie 1 à allonger.
# Elle sera uploadée comme référence vidéo (mode v2v) pour la cohérence du personnage.
PART1_VIDEO = "assets/part1.mp4"

# ── PROMPT PARTIE 2 ───────────────────────────────────────────
# Continuer l'histoire là où la partie 1 s'arrête.
# Claude Code écrit un script centré sur : détails produit, bénéfices, CTA.
PROMPT = """
REMPLACER PAR LE PROMPT PARTIE 2.
Claude Code le génère en continuant depuis la fin de la partie 1.
Focus : détails produit, avantages concrets, CTA fort.
"""
# ─────────────────────────────────────────────────────────────

SCALE = "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2"


def main():
    part1_path = os.path.join(os.path.dirname(__file__), PART1_VIDEO)
    v = next_version(OUT, "part2")
    part2_file = os.path.join(OUT, f"part2_v{v}.mp4")
    final_file = os.path.join(OUT, f"extended_v{v}.mp4")

    print("Upload partie 1 comme référence vidéo (v2v)...", flush=True)
    ref_video_url = upload_file(part1_path, "video/mp4")

    print(f"\n=== Génération partie 2 (8s, 1080p, v2v) ===", flush=True)
    task_id = generate_video(
        PROMPT,
        duration=8,
        aspect_ratio="9:16",
        resolution="1080p",
        ref_videos=[ref_video_url],
        # NOTE : ref_videos est EXCLUSIF avec ref_images et first/last_frame
    )

    task_data = poll(task_id, "Part2")
    if not download(task_data, part2_file):
        print("Génération partie 2 échouée.")
        sys.exit(1)

    print("\n=== Assembly : normalisation + concat ===", flush=True)
    norm1 = os.path.join(OUT, "tmp_norm1.mp4")
    norm2 = os.path.join(OUT, "tmp_norm2.mp4")
    concat_txt = os.path.join(OUT, "tmp_concat.txt")

    subprocess.run([FFMPEG, "-i", part1_path, "-vf", SCALE, "-c:v", "libx264", "-c:a", "aac", "-r", "30", "-y", norm1], capture_output=True)
    subprocess.run([FFMPEG, "-i", part2_file, "-vf", SCALE, "-c:v", "libx264", "-c:a", "aac", "-r", "30", "-y", norm2], capture_output=True)

    with open(concat_txt, "w") as f:
        f.write(f"file '{norm1}'\nfile '{norm2}'\n")

    subprocess.run([FFMPEG, "-f", "concat", "-safe", "0", "-i", concat_txt, "-c:v", "libx264", "-c:a", "aac", "-y", final_file], capture_output=True)

    for tmp in [norm1, norm2, concat_txt]:
        try:
            os.remove(tmp)
        except Exception:
            pass

    size = os.path.getsize(final_file) // 1024
    print(f"\nDONE → {final_file} ({size}KB)", flush=True)


if __name__ == "__main__":
    main()
