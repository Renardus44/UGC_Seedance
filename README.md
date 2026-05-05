# UGC Seedance

Cloner des vidéos UGC performantes TikTok Shop avec Seedance 2.0 via kie.ai.

## Setup

```bash
cd f:\UGC_Seedance
pip install -r requirements.txt
cp .env.example .env
# Éditer .env : ajouter KIE_KEY=ta-clé-kie-ai
```

## Utilisation

Ouvrir Claude Code dans ce dossier et dire :
> "Clone cette vidéo avec mon produit [X]" + déposer ta vidéo de référence et les images produit dans le bon dossier `assets/`

## Templates disponibles

| Dossier | Usage |
|---|---|
| `01_talking_head/` | Personne parle à la caméra sur le produit |
| `02_product_unboxing/` | Ouverture packaging + réaction |
| `03_faceless_lifestyle/` | Plans esthétiques sans visage |
| `04_frames_to_video/` | Animation START→END frame (équivalent Veo 3.1) |
| `05_extend_and_stitch/` | Allonger un clip existant |

## API

Seedance 2.0 via **kie.ai** (`api.kie.ai`) — 1080p, 9:16, 4-15 secondes.
Modèle : `bytedance/seedance-2`
