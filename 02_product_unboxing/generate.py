import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from kie_client import upload_file, generate_video, poll, download, next_version

ASSETS = os.path.join(os.path.dirname(__file__), "assets")
OUT    = os.path.join(ASSETS, "outputs")
os.makedirs(OUT, exist_ok=True)

# ── PROMPT ────────────────────────────────────────────────────
PROMPT = """
REMPLACER PAR LE PROMPT.
Claude Code le génère depuis ta vidéo de référence et ton produit.
"""
# ─────────────────────────────────────────────────────────────

# Images produit à uploader (boîte + produit)
# @Image1 = boîte/packaging, @Image2 = produit lui-même
BOX_IMAGE     = "assets/box.jpg"
PRODUCT_IMAGE = "assets/product.jpg"

def main():
    v = next_version(OUT, "unboxing")
    out_file = os.path.join(OUT, f"unboxing_v{v}.mp4")

    print("Upload assets...", flush=True)
    box_url     = upload_file(os.path.join(os.path.dirname(__file__), BOX_IMAGE), "image/jpeg")
    product_url = upload_file(os.path.join(os.path.dirname(__file__), PRODUCT_IMAGE), "image/jpeg")

    print(f"\n=== Génération unboxing (8s, 1080p, 9:16) ===", flush=True)
    task_id = generate_video(
        PROMPT,
        duration=8,
        aspect_ratio="9:16",
        resolution="1080p",
        ref_images=[box_url, product_url],
    )

    task_data = poll(task_id, "Unboxing")
    if not download(task_data, out_file):
        print("Génération échouée. Vérifier le prompt.")
        sys.exit(1)

    print(f"\nDONE → {out_file}", flush=True)

if __name__ == "__main__":
    main()
