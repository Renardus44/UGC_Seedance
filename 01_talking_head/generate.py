import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from kie_client import upload_file, generate_video, poll, download, next_version

ASSETS = os.path.join(os.path.dirname(__file__), "assets")
OUT    = os.path.join(ASSETS, "outputs")
os.makedirs(OUT, exist_ok=True)

# ── PROMPT ────────────────────────────────────────────────────
# Claude Code écrit ce prompt pour toi à partir de ta vidéo de référence.
# Structure : décor → personnage → caméra → produit (@Image1...) → beats → ton → style → ligne émotionnelle
PROMPT = """
REMPLACER PAR LE PROMPT.
Claude Code le génère depuis ta vidéo de référence et ton produit.
"""
# ─────────────────────────────────────────────────────────────

# Image de référence optionnelle (style, décor, personnage)
# None = génération text-to-video pure
REF_IMAGE = None  # ex: "assets/ref_character.jpg"

def main():
    v = next_version(OUT, "talking_head")
    out_file = os.path.join(OUT, f"talking_head_v{v}.mp4")

    ref_urls = []
    if REF_IMAGE:
        ref_path = os.path.join(os.path.dirname(__file__), REF_IMAGE)
        print("Upload image de référence...", flush=True)
        ref_urls.append(upload_file(ref_path, "image/jpeg"))

    print(f"\n=== Génération talking head (8s, 1080p, 9:16) ===", flush=True)
    task_id = generate_video(
        PROMPT,
        duration=8,
        aspect_ratio="9:16",
        resolution="1080p",
        ref_images=ref_urls or None,
    )

    task_data = poll(task_id, "TalkingHead")
    if not download(task_data, out_file):
        print("Génération échouée. Vérifier le prompt (peau nue, marques, visages réels).")
        sys.exit(1)

    print(f"\nDONE → {out_file}", flush=True)

if __name__ == "__main__":
    main()
