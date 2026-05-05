import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from kie_client import upload_file, generate_video, poll, download, next_version

ASSETS = os.path.join(os.path.dirname(__file__), "assets")
OUT    = os.path.join(ASSETS, "outputs")
os.makedirs(OUT, exist_ok=True)

# ── PROMPT ────────────────────────────────────────────────────
# Ce mode est l'équivalent du "Frames to Video" de Veo 3.1.
# Seedance anime la transition entre START et END frame.
# Le prompt décrit le MOUVEMENT entre les deux frames, pas le contenu visuel.
PROMPT = """
REMPLACER PAR LE PROMPT DE TRANSITION.
Claude Code le génère depuis tes frames START/END et le segment du blueprint.
Décrire : le mouvement, l'énergie, la transition — pas le visage ni les vêtements (déjà visibles dans les frames).
"""
# ─────────────────────────────────────────────────────────────

# Frames START et END générées par Nano Banana Pro ou autre modèle image
START_FRAME = "assets/seg_start.png"
END_FRAME   = "assets/seg_end.png"

def main():
    v = next_version(OUT, "seg")
    out_file = os.path.join(OUT, f"seg_v{v}.mp4")

    print("Upload frames START et END...", flush=True)
    start_url = upload_file(os.path.join(os.path.dirname(__file__), START_FRAME), "image/png")
    end_url   = upload_file(os.path.join(os.path.dirname(__file__), END_FRAME), "image/png")

    print(f"\n=== Génération frames-to-video (8s, 1080p, 9:16) ===", flush=True)
    task_id = generate_video(
        PROMPT,
        duration=8,
        aspect_ratio="9:16",
        resolution="1080p",
        first_frame_url=start_url,
        last_frame_url=end_url,
        # NOTE : first_frame_url + last_frame_url est EXCLUSIF avec ref_images et ref_videos
    )

    task_data = poll(task_id, "FramesToVideo")
    if not download(task_data, out_file):
        print("Génération échouée. Vérifier que les frames sont nettes et cohérentes.")
        sys.exit(1)

    print(f"\nDONE → {out_file}", flush=True)

if __name__ == "__main__":
    main()
