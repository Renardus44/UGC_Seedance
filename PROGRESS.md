# Progression - Campagne Abroller

Date: 2026-05-12 (mis à jour)

## Contexte

Projet UGC Seedance pour TikTok Shop France.
Campagne en cours: ab trainer blanc/violet dans `03_faceless_lifestyle/abroller`.

Objectif actuel: copier des videos fitness TikTok en gardant une structure proche de la reference, mais en construisant progressivement une persona/avatar reutilisable pour la niche fitness puis lifestyle.

## Etat du dossier

Fichier de generation principal:

- `03_faceless_lifestyle/abroller/generate.py`

References disponibles dans le dossier abroller:

- `ref_video_trimmed.mp4`: video de reference utilisee pour mouvement/cadrage/structure
- `ref1.webp`, `ref2.webp`, `ref3.webp`: references visuelles produit/decor
- `avatar 1.png`: ancien avatar encore present
- `outputs/abroller_v1.mp4` a `outputs/abroller_v4.mp4`: generations deja produites

## Ce qui a ete compris

- La meilleure version produite jusqu'ici semble etre `abroller_v1.mp4`.
- Le probleme principal observe: Seedance recopie le texte visible dans la video de reference.
- Les instructions du type `No on-screen text` ne suffisent pas toujours, car le texte de la reference video est traite comme un element visuel.
- Pour produire rapidement, decision temporaire: accepter le texte de la reference et se concentrer d'abord sur scene, mouvement, produit et avatar.
- La personnalisation du texte sera traitee plus tard, probablement en post-production ou via un workflow video propre sans texte.

## Decisions de workflow

Workflow court terme:

1. Garder la video de reference telle quelle.
2. Utiliser un avatar/persona comme reference explicite `@Image1`.
3. Utiliser les images produit en `@Image2` et `@Image3`.
4. Utiliser `@Video1` pour mouvement, cadrage, rythme et structure TikTok.
5. Produire une nouvelle version et juger surtout avatar, scene, produit, naturel et energie.

Workflow probable pour iterations futures:

- Tester une reference video floutee/masquee pour eviter la recopie du texte.
- Tester une master frame generee avec l'avatar dans la scene, puis animation video.
- Ajouter le texte final en post-production pour garder controle, lisibilite et orthographe.

## Avatar/persona

Un nouvel avatar a ete teste visuellement:

- Premiere version: cheveux fonces, tenue noire/grise.
- Probleme identifie: trop proche de la femme de la video reference, risque de manque de differenciation.
- Deuxieme version: cheveux auburn/cuivres, tenue taupe/mauve.
- Avis: meilleure direction pour une persona fitness differenciante.

Important:

- Le fichier temporaire `avatar_postpartum_fitness.png` a ete supprime.
- Le terme "postpartum" ne doit pas etre fige dans les noms de fichier ou prompts tant que le positionnement n'est pas valide.
- Nom conseille pour le futur avatar valide: `avatar_fitness_auburn_v1.png` ou `avatar_fitness_persona_v1.png`.

## Modifications deja faites

Dans `03_faceless_lifestyle/abroller/generate.py`:

- Le script envoie maintenant un avatar comme `@Image1`.
- Les references produit sont decalees en `@Image2` et `@Image3`.
- La video de reference reste `@Video1`.
- La consigne contradictoire `ABSOLUTELY NO text...` a ete retiree.
- Le prompt demande maintenant de preserver le style TikTok de la reference sans ajouter de nouveaux logos/watermarks/captions.
- Apres suppression du nouvel avatar temporaire, le script repointe actuellement vers `avatar 1.png`.
- Le libelle personnage est redevenu neutre: `Fitness woman`.

Mise a jour 2026-05-12:

- La methode ayant produit `abroller_v1.mp4` a ete clarifiee.
- Le setup valide est fal.ai `bytedance/seedance-2.0/reference-to-video`.
- Mapping valide: `@Image1` avatar, `@Image2/@Image3` produit/decor, `@Video1` video reference.
- Le nouvel avatar auburn a ete copie sous `03_faceless_lifestyle/abroller/avatar_fitness_auburn_v1.png`.
- `generate.py` pointe maintenant vers `avatar_fitness_auburn_v1.png`.
- Generation test lancee avec ce setup.
- Sortie produite: `03_faceless_lifestyle/abroller/outputs/abroller_v5.mp4`.
- Taille: 2260152 bytes, environ 2207 KB.
- Evaluation utilisateur: echec complet par rapport a `abroller_v1.mp4`, perte de realisme.
- Cause probable: v5 n'etait pas une reproduction stricte de v1. Deux lignes du prompt avaient ete modifiees:
  - `avatar, face, hair and body reference. Fitness woman`
  - `auburn wavy hair`
- Correction appliquee: retour aux lignes exactes du prompt v1:
  - `avatar and body reference. Slightly overweight postpartum mother`
  - `dark long hair`
- Le fichier avatar reste `avatar_fitness_auburn_v1.png`.
- Prochain test conseille: relancer avec uniquement l'avatar change, sans autre modification prompt/params.
- Test propre lance ensuite avec prompt v1 restaure + seul changement avatar.
- Sortie produite: `03_faceless_lifestyle/abroller/outputs/abroller_v6.mp4`.
- Taille: environ 2221 KB.
- Seed fal.ai retourne: `663245622`.
- Evaluation utilisateur de v6: echec aussi.
- Problemes observes:
  - perte du mouvement camera/authenticite de v1
  - avatar percu comme enceinte
  - ressemblance faible avec l'avatar fourni
- Diagnostic provisoire:
  - le prompt v1 contient `Slightly overweight postpartum mother`, ce qui peut pousser Seedance vers une silhouette enceinte/post-partum trop marquee
  - le prompt contient `dark long hair`, en conflit avec l'avatar auburn
  - le prompt demande `Static camera`, ce qui peut contredire le mouvement camera authentique observe dans la reference
  - sans seed v1, la reproduction exacte du rendu v1 reste non garantie
- Nouvelle decision: pour copier une video, ne pas redetailler camera/decor/mouvement si cela peut contredire `@Video1`.
- `generate.py` a ete simplifie: il demande maintenant de creer la meme video que `@Video1`, avec meme mouvement camera/cadrage/pacing/realisme, puis de remplacer la femme par `@Image1`.
- Tentative V7 lancee avec prompt "copie @Video1, remplace seulement la femme".
- Resultat: echec fal.ai 422 `content_policy_violation`, raison `Output video has sensitive content`, `partner_validation_failed`.
- Hypothese: certains termes du prompt V7 peuvent avoir augmente le risque moderation (`body reference`, `athletic-curvy realistic body`, `body rhythm`) combines a la scene chambre/exercice.
- Etat des outputs apres verification: `abroller_v7.mp4` existe finalement dans `outputs`, taille 3353073 bytes, timestamp 2026-05-12 15:34:55.
- Une variante V7-safe a ensuite ete preparee:
  - meme logique "copie @Video1"
  - retrait des termes `body reference`, `athletic-curvy realistic body`, `body rhythm`
  - ajout de `adult fitness creator`, `comfortable covered workout clothing`, `full-length leggings`
- Sortie produite par cette variante: `03_faceless_lifestyle/abroller/outputs/abroller_v8.mp4`.
- Taille: 2397541 bytes, environ 2341 KB.
- Seed fal.ai retourne: `1546026991`.
- Evaluation utilisateur de v7/v8: en attente.

## Point de doute important

La methode de prompting Seedance 2.0 n'est pas encore stabilisee.
Il faut reunir plus de donnees sur:

- comment Seedance pondere `@Image1` vs `@Video1`
- comment forcer `@Image1` pour l'identite
- comment utiliser `@Video1` seulement pour mouvement/cadrage
- comment eviter que la video source impose l'identite ou le texte
- differences pratiques entre reference-to-video, image-to-video, frames-to-video et video-to-video

Un premier fichier de notes a ete cree depuis `video-prompt-builder.skill`:

- `SEEDANCE_PROMPTING.md`

Conclusion de cette extraction: le `.skill` donne surtout une methode de structuration video
(timeline, camera, rythme, arc d'energie), mais ne resout pas directement la ponderation
entre `@Image1` et `@Video1`.

Mise a jour 2026-05-12:

- `seedance_expert_guide.md` a ete analyse et integre dans `SEEDANCE_PROMPTING.md`.
- Apport utile: vocabulaire camera, mouvement, UGC, acting, micro-expressions, contexte quotidien.
- Point a ignorer pour l'instant: `@HERO` et `@CREATIVE`, non confirmes cote fal.ai.

Prompt de recherche propose:

```text
Je travaille avec Seedance 2.0 via fal.ai en mode reference-to-video. Mon objectif est de copier la structure/mouvement d'une video fitness TikTok, tout en remplacant l'avatar par une persona fournie en image.

Peux-tu rechercher et synthetiser les meilleures pratiques de prompting Seedance 2.0 :
1. Comment utiliser @Image1, @Image2, @Video1 dans le prompt.
2. Comment forcer le modele a utiliser @Image1 pour l'identite/personnage.
3. Comment limiter @Video1 au mouvement, cadrage, rythme, decor.
4. Comment eviter que le modele copie l'identite ou le texte de @Video1.
5. Exemples de prompts complets pour fitness/UGC/TikTok.
6. Pieges connus avec texte a l'ecran, watermark, visage, vetements, corps.
7. Recommandations de workflow entre reference-to-video, image-to-video, et video-to-video.

Je veux une synthese pratique, orientee production, pas juste de la theorie.
```

## Session 2026-05-12 — Résultats

### v7 validée ✅
- **`abroller_v7.mp4` (3.35MB)** — meilleure version produite
- Avatar : `avatar_fitness_auburn_v1.png`
- Prompt : structure v1 avec description avatar corrigée (voir `SEEDANCE_PROMPTING.md`)
- Résultat : scène, mouvement, réalisme TikTok corrects

### Leçon principale
Ne pas décrire physiquement le personnage dans le prompt quand on fournit un avatar @Image1.
La description "Slightly overweight postpartum mother" écrasait @Image1 → personnage générique.
Solution : "use @Image1 exactly as the avatar, face, hair and body reference. Do not change her appearance."

### Prompt validé
Voir `SEEDANCE_PROMPTING.md` — section "Règles validées en production".

## Prochaines etapes

1. **Retirer le texte** : flouter zone texte dans `ref_video_trimmed.mp4` avec ffmpeg → `ref_video_no_text.mp4`
2. **Changer un élément de décor** : modifier une ligne du prompt décor et tester l'impact
3. Fermer Codex/autres sessions Claude avant chaque génération (conflit fichier)
