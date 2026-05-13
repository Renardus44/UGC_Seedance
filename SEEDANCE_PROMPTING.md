# Seedance Prompting - Notes extraites

Sources analysees:

- `video-prompt-builder.skill`
- `seedance_expert_guide.md`
- Sessions de production abroller v1→v7 (2026-05-05 à 2026-05-12)

Date: 2026-05-12

---

## Règles validées en production (abroller v7)

### Règle 1 — Ne jamais décrire physiquement le personnage si on a un avatar @Image1

La description textuelle du corps/visage **écrase** l'image de référence. Seedance suit le texte en priorité.

❌ Ce qui casse l'avatar :
```text
Woman: use @Image1 as the avatar. Slightly overweight postpartum mother, dark long hair, natural face...
```
→ Seedance génère un personnage générique "postpartum mother" et ignore @Image1.

✅ Ce qui préserve l'avatar :
```text
Woman: use @Image1 exactly as the avatar, face, hair and body reference. Do not change her appearance.
Match her auburn wavy hair, natural face, realistic build precisely, wearing [vêtements]...
```
→ Seedance utilise @Image1 comme référence principale. La description se limite aux vêtements.

### Règle 2 — @Video1 est indispensable pour le réalisme et le mouvement

Sans `video_urls` (images-only) : scène correcte mais mouvement et réalisme TikTok perdus (testé v3).
Avec `@Video1` : cadrage, rythme, éclairage, texture naturelle préservés.

### Règle 3 — Structure prompt validée pour reference-to-video avec avatar

```text
[Durée, ratio, décor, éclairage]

Woman: use @Image1 exactly as the avatar, face, hair and body reference. Do not change her appearance.
Match her [cheveux], [visage], [morphologie] precisely, wearing [vêtements précis].

[Setup caméra : angle, distance, statique/handheld]

She uses [produit] shown in @Image2 and @Image3, matching the style of @Video1,
[description produit]. [Description mouvement].

[0:00-0:02] ...
[0:02-0:06] ...
[0:06-0:08] ...

[Ton et énergie]

Preserve the same casual TikTok overlay style and overall visual structure from @Video1.
Do not add new logos, new watermarks, extra captions, or extra UI beyond the reference style.

The feeling of [ligne émotionnelle].
```

### Règle 4 — Seedance reproduit le texte de @Video1

Les instructions "ABSOLUTELY NO text", "No on-screen text" ne suffisent pas.
Seedance reproduit visuellement les overlays texte qu'il voit dans la vidéo de référence.

Solutions :
1. Flouter la zone texte dans la vidéo avant envoi (ffmpeg) → créer `ref_video_no_text.mp4`
2. Post-production : générer vidéo propre + ajouter texte dans éditeur TikTok

### Règle 5 — Ne jamais laisser un autre agent modifier generate.py pendant une génération

Codex ou d'autres sessions Claude réécrivent automatiquement le fichier. Fermer tous les autres agents avant de lancer une génération.

---

## Ce que le fichier apporte

Le fichier `.skill` n'est pas un guide specifique a Seedance 2.0 reference-to-video avec `@Image1` / `@Video1`.
Il sert surtout a construire des prompts video tres structures, avec:

- une timeline shot-by-shot
- des descriptions precises de camera, mouvement, rythme et transitions
- une carte de densite des effets
- un arc d'energie narratif

Pour notre projet Abroller, la valeur principale est donc la methode de structuration du prompt, pas une recette magique pour forcer l'identite d'un avatar.

Le fichier `seedance_expert_guide.md` ajoute surtout:

- vocabulaire camera et mouvement utile
- framework UGC/talking-head
- importance de l'acting, des micro-expressions et du contexte quotidien
- templates par niche

Attention: ce fichier mentionne aussi `@HERO` et `@CREATIVE`, mais cette convention n'est pas confirmee dans la documentation fal.ai que nous utilisons. Pour le projet actuel, rester sur les tags confirmes: `@Image1`, `@Image2`, `@Video1`.

## Confirmation officielle fal.ai

Documentation fal.ai reference-to-video:

- `image_urls`: images de reference. Les referencer dans le prompt avec `@Image1`, `@Image2`, etc.
- `video_urls`: videos de reference. Les referencer dans le prompt avec `@Video1`, `@Video2`, etc.
- `audio_urls`: audios de reference. Les referencer avec `@Audio1`, `@Audio2`, etc.
- Limites fal.ai reference-to-video: jusqu'a 9 images, 3 videos, 3 audios, 12 fichiers max au total.
- Les videos doivent etre en MP4/MOV, duree combinee 2 a 15 secondes, total sous 50 MB, resolution video reference autour de 480p a 720p.

Source:

- https://fal.ai/models/bytedance/seedance-2.0/reference-to-video/api
- https://fal.ai/docs/model-api-reference/video-generation-api/bytedance-seedance-2.0-reference-to-video

Conclusion pour notre script `abroller/generate.py`:

```python
"image_urls": [avatar_url, ref1_url, ref2_url],
"video_urls": [video_url],
```

Mapping fal.ai:

- `@Image1` = `avatar_url`
- `@Image2` = `ref1_url`
- `@Image3` = `ref2_url`
- `@Video1` = `video_url`

Ce mapping est donc confirme officiellement cote fal.ai.

## Methode validee par `abroller_v1.mp4`

La meilleure generation connue, `03_faceless_lifestyle/abroller/outputs/abroller_v1.mp4`,
a ete produite le 2026-05-05 vers 21:10 avec ce setup:

- Plateforme: fal.ai
- Endpoint: `bytedance/seedance-2.0/reference-to-video`
- Resolution: `720p`
- Duration: `8`
- Aspect ratio: `9:16`
- Audio: `generate_audio=False`

Mapping utilise:

```python
image_urls = [avatar_url, ref1_url, ref2_url]
video_urls = [video_url]
```

Correspondance:

- `@Image1` = avatar/persona
- `@Image2` = reference produit/decor `ref1.webp`
- `@Image3` = reference produit/decor `ref2.webp`
- `@Video1` = `ref_video_trimmed.mp4`

Phrase cle ayant fonctionne pour remplacer la personne:

```text
Woman: use @Image1 as the avatar, face, hair and body reference.
```

Separation des roles:

```text
She uses the ab slide fitness machine shown in @Image2 and @Image3, matching the style of @Video1.
```

Directive video:

```text
Preserve the same casual TikTok overlay style and overall visual structure from @Video1.
Do not add new logos, new watermarks, extra captions, or extra UI beyond the reference style.
```

Point prouve par test negatif:

- `abroller_v3.mp4` aurait ete genere sans `video_urls`.
- Resultat: scene moins bonne.
- Conclusion: `@Video1` est indispensable pour retrouver le bon cadrage, decor, mouvement et rythme.

Regle pratique:

Pour changer uniquement l'avatar, garder le prompt, les parametres et les references video/produit.
Remplacer seulement le fichier avatar passe en premiere position de `image_urls`.

Note apres test v5:

- `abroller_v5.mp4` n'etait pas une reproduction stricte de v1.
- Le fichier avatar avait ete change, mais deux lignes du prompt avaient aussi ete modifiees.
- Resultat utilisateur: perte forte de realisme.
- Regle renforcee: pour tester un nouvel avatar, ne modifier qu'une seule variable a la fois.
- Reproduction stricte v1 + nouvel avatar = prompt v1 original + endpoint/params v1 + seul changement du fichier upload en `@Image1`.

Note apres test v6:

- V6 a montre que le prompt v1 contient des contradictions pour notre objectif actuel.
- Si l'objectif est de copier la video reference, ne pas redetailler la camera avec `static camera` ou `tripod-mounted`.
- La video reference doit etre la source principale pour mouvement, cadrage, pacing, decor et realisme.
- Le prompt doit simplement dire: meme video que `@Video1`, mais remplacer la femme par l'avatar de `@Image1`.
- Eviter aussi les descriptions avatar contradictoires avec l'image, comme `dark long hair` si l'avatar est auburn.

## Principes utiles a retenir

### 1. Prompt = direction de realisation

Le prompt doit ressembler a des notes de realisateur, pas a une intention vague.

Mauvais:

```text
Make a TikTok fitness video with this woman using the ab roller.
```

Meilleur:

```text
8-second vertical TikTok-style home fitness video. Static side camera at knee height,
medium-wide framing, warm purple bedroom lighting. The woman starts on the ab trainer,
hands on handles, knees on the roller platform, then performs 2-3 smooth crunch reps.
```

### 2. Decouper par timestamps

Seedance doit recevoir une progression temporelle claire.

Format conseille:

```text
[0:00-0:02] Starting position, still for half a second, hands gripping handles.
[0:02-0:06] Smooth abdominal crunch repetitions, knees slide toward chest and back.
[0:06-0:08] Continues the movement, focused natural expression, steady rhythm.
```

### 3. Decrire le resultat visuel, pas le logiciel

Le `.skill` insiste sur une regle importante:
il faut decrire ce que le spectateur voit, pas une technique de montage abstraite.

Mauvais:

```text
Apply a digital zoom keyframe.
```

Meilleur:

```text
The frame slowly pushes closer toward her upper body while she completes the rep.
```

### 4. Precision camera et mouvement

Inclure:

- angle camera
- distance
- hauteur
- type de mouvement
- stabilite
- vitesse
- transitions si plusieurs plans

Exemple:

```text
Static tripod camera, medium-wide side profile shot, slight elevation, full body and ab trainer visible.
No dramatic camera movement; only subtle natural phone-video softness.
```

### 5. Densite adaptee a la duree

Pour 5-10 secondes, le `.skill` recommande un format court et punchy:

- 4 a 7 shots si montage multi-plans
- 1 moment signature maximum
- eviter de surcharger chaque seconde

Pour notre cas abroller, qui est un plan fitness simple, il vaut mieux:

- 1 plan principal
- 3 beats temporels
- pas d'effets de brand film inutiles

### 6. Une video doit avoir un arc d'energie

Meme une video simple doit avoir une progression:

- accroche visuelle au debut
- action lisible au milieu
- fin intentionnelle

Pour abroller:

```text
Act 1: quiet setup, she gets into position.
Act 2: controlled repetitions, product use becomes clear.
Act 3: steady final rep, calm focused expression.
```

### 7. Pour UGC, realisme avant cinematographie

Pour les videos UGC/TikTok, ne pas surcharger le prompt avec du vocabulaire trop "brand film".
Seedance doit comprendre une video de smartphone credible, pas une publicite studio.

Termes utiles:

- authentic no-filter energy
- casual TikTok visual structure
- natural camera shake
- relatable everyday bedroom
- calm solo session
- subtle phone-video softness
- natural body language
- micro-expressions

Termes a utiliser avec prudence dans notre niche:

- cinematic
- professional
- studio
- perfect
- hyper-detailed
- stunning

### 8. Decrire l'acting

Le guide expert insiste sur les micro-actions et le langage corporel.
Pour nos videos fitness, cela peut aider beaucoup.

Exemples:

```text
She briefly adjusts her hand grip before starting the movement.
Her expression stays focused but relaxed, breathing steady.
She keeps her shoulders soft and controlled, not performing for the camera.
```

### 9. Vocabulaire camera utile

Pour notre usage:

- static tripod camera
- medium-wide side profile shot
- full body visible
- slight elevation
- natural camera shake
- selfie mode / UGC face-and-shoulder framing (pour talking head)
- focus rack (si produit au premier plan puis visage)
- hard cut / cross dissolve (si plusieurs plans)

Pour les videos produit/macro futures:

- 100mm macro lens
- probe lens
- condensation droplets
- glossy surface
- speed ramp

Pour les videos lifestyle/decor futures:

- 35mm wide-angle
- smooth glide
- soft ambient LED
- golden hour

## Ce que le fichier ne resout pas

Le `.skill` ne donne pas de reponse directe sur:

- comment Seedance pondere `@Image1` contre `@Video1`
- comment forcer une identite fournie en image
- comment empecher la copie du texte visible dans une video reference
- comment eviter le melange entre l'avatar et la personne de la video source

Ces points devront etre testes empiriquement avec Seedance.

## Structure adaptee a notre cas Reference-to-Video

Pour copier une video fitness tout en remplacant l'avatar, utiliser une structure en blocs:

```text
Goal:
Create an 8-second vertical TikTok-style home fitness video using the recurring fitness persona from @Image1.

Identity reference:
Use @Image1 for the woman's face, hair color, skin tone, body shape, and overall identity.
The woman in the final video should match @Image1, not the woman in @Video1.

Product reference:
Use @Image2 and @Image3 for the ab trainer product: white frame, purple foam rollers, compact home fitness machine.

Motion reference:
Use @Video1 for exercise rhythm, side camera angle, body movement, bedroom composition, and casual TikTok structure.
Do not use @Video1 as the identity reference.

Scene:
Night bedroom, cozy bed, vanity mirror, warm purple LED ambient lighting, authentic home workout mood.

Camera:
Static tripod or phone camera, medium-wide side profile shot, full body and ab trainer visible, slight elevation.

Action timeline:
[0:00-0:02] Starting position on the ab trainer, hands on handles, knees on the roller platform.
[0:02-0:06] Smooth abdominal crunch repetitions, knees sliding toward chest and back, 2-3 reps.
[0:06-0:08] Continues the final rep with steady rhythm and calm focused energy.

Style:
Casual TikTok home fitness video, realistic phone-video texture, no polished studio advertising.

Text/overlays:
Preserve the same casual TikTok overlay style and overall visual structure from @Video1.
Do not add new logos, new watermarks, extra captions, or extra UI beyond the reference style.

Emotional line:
The feeling of choosing yourself even during a quiet night at home.
```

## Variante si on veut une video propre sans texte

Utiliser seulement quand on decide de ne pas garder le texte de la reference:

```text
Text/overlays:
Do not copy any text, captions, subtitles, stickers, logos, watermarks, or UI from @Video1.
No on-screen text or written words anywhere. The final video must be clean so text can be added later in post-production.
```

## Variante si la reference video doit seulement guider le mouvement

```text
Use @Video1 only as a motion and composition reference.
Match the exercise rhythm, camera angle, framing, and pacing.
Do not copy the woman, clothing, face, hair, body shape, text, or overlays from @Video1.
```

Attention: cette consigne peut reduire la similarite avec la reference, mais elle peut aider a proteger l'identite de la persona.

## Format recommande pour nos prompts courts

Pour les videos UGC fitness de 8 secondes:

1. Goal
2. Identity reference
3. Product reference
4. Motion reference
5. Scene
6. Camera
7. Action timeline
8. Style
9. Text/overlays
10. Emotional line

Ce format est plus utile pour nous que le format complet du `.skill` en 4 sections, car nos videos ne sont pas des brand films multi-effets.

## A tester

Tests a faire pour apprendre comment Seedance reagit:

1. Meme prompt avec `@Image1` avatar + `@Video1` reference non modifiee.
2. Meme prompt avec `@Image1` avatar + `@Video1` floutee sur le texte.
3. Meme prompt sans `@Video1`, uniquement images + description precise du mouvement.
4. Master frame generee avec l'avatar dans la scene, puis animation a partir de cette image.
5. Comparer a chaque fois:
   - conservation de l'identite
   - qualite du mouvement
   - copie du texte
   - visibilite produit
   - similarite TikTok
