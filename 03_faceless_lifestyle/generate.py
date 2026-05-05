import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from kie_client import upload_file, generate_video, poll, download, next_version

ASSETS = os.path.join(os.path.dirname(__file__), "assets")
OUT    = os.path.join(ASSETS, "outputs")
os.makedirs(OUT, exist_ok=True)

# ── PROMPT ────────────────────────────────────────────────────
# IMPORTANT : éviter jambes nues, vêtements moulants, shorts → modération.
# Utiliser "light linen wide-leg trousers", "long cotton dress", etc.
PROMPT = """
REMPLACER PAR LE PROMPT.
Claude Code le génère depuis ta vidéo de référence et ton produit.
"""
# ─────────────────────────────────────────────────────────────

# @Image1 = plan large (décor/ambiance), @Image2 = plan détail/produit, @Image3 = produit seul
REF_WIDE    = "assets/ref_wide.jpg"
REF_DETAIL  = "assets/ref_detail.jpg"
PRODUCT_IMG = "assets/product.jpg"

def main():
    v = next_version(OUT, "faceless")
    out_file = os.path.join(OUT, f"faceless_v{v}.mp4")

    print("Upload frames de référence et produit...", flush=True)
    wide_url    = upload_file(os.path.join(os.path.dirname(__file__), REF_WIDE), "image/jpeg")
    detail_url  = upload_file(os.path.join(os.path.dirname(__file__), REF_DETAIL), "image/jpeg")
    product_url = upload_file(os.path.join(os.path.dirname(__file__), PRODUCT_IMG), "image/jpeg")

    print(f"\n=== Génération faceless lifestyle (8s, 1080p, 9:16) ===", flush=True)
    task_id = generate_video(
        PROMPT,
        duration=8,
        aspect_ratio="9:16",
        resolution="1080p",
        ref_images=[wide_url, detail_url, product_url],
    )

    task_data = poll(task_id, "Faceless")
    if not download(task_data, out_file):
        print("Génération échouée. Si < 1KB : vérifier descriptions vêtements (modération).")
        sys.exit(1)

    print(f"\nDONE → {out_file}", flush=True)

if __name__ == "__main__":
    main()
