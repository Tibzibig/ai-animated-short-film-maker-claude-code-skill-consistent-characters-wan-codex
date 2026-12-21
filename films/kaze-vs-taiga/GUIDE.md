# Kaze vs Taiga, épisode 1 : « Le duel sans vainqueur »

Épisode d'anime de 16:9, d'environ 38 s : 12 plans de 2 à 3,6 s, plus 2 s de carton de fin.
Il y a deux rivaux, deux transformations et deux chocs, et le combat finit sans vainqueur.

> **Pourquoi Kaze et Taiga, et pas Naruto et Goku ?** Naruto et Goku appartiennent à leurs ayants droit
> (Shueisha, Toei, Bandai Namco…). Le générateur d'images (Codex/ChatGPT) refuse en général de les copier,
> et une vidéo qui les reprend ne peut pas être publiée sans risque. Kaze (un ninja du vent avec une forme
> « feu de renard ») et Taiga (un artiste martial avec une forme « tempête ») gardent l'esprit de ce duel
> avec des personnages originaux, qui sont à toi.

## Où on en est (0 crédit dépensé)
| Étape | Statut |
|---|---|
| Outils Python (Pillow, numpy), ffmpeg | OK (`doctor`) |
| Plan du réalisateur `film.json` (12 plans, 4 fiches de personnages) | écrit et vérifié (`status`) |
| Les 16 prompts d'image (`apercu-prompts-dry-run.txt`) | générés en dry-run, rien n'a été envoyé |
| Codex CLI (images) | **à installer chez toi** |
| ComfyUI + WAN 2.2 (animation) | **à installer chez toi** (il faut un GPU NVIDIA, de préférence 16 Go) |

## Le découpage
| Plan | Taille | Ce qu'on voit | Forme |
|---|---|---|---|
| s01 | très large | les deux combattants sur leur pilier rocheux, coucher de soleil, vent | normale |
| s02 | MCU | Kaze sourit et fait un signe de concentration | normale |
| s03 | MCU | Taiga fait craquer ses poings | normale |
| s04 | large | 1er choc en plein vol : le poing contre les protège-bras, onde de choc | normale |
| s05 | moyen | Kaze, accroupi, commence à se transformer, des flammes violettes montent | **transformation** |
| s06 | gros plan | Kaze en forme « feu de renard » : yeux ambre, cape de flammes à 3 queues | renard |
| s07 | large | Taiga se transforme : cheveux argent, éclairs bleus, rochers qui flottent | **transformation** |
| s08 | très gros plan | les yeux bleus électriques de Taiga | tempête |
| s09 | large | choc final : poing de feu violet contre poing de foudre | renard + tempête |
| s10 | très large | un dôme de lumière au-dessus du canyon (aucun visage) | - |
| s11 | plongée | dans le cratère, les deux sur le dos, revenus à la normale, ils rient | normale |
| s12 | moyen | ils se tapent le poing : **aucun vainqueur** | normale |
| fin | carton | « AUCUN VAINQUEUR. » / « Épisode 1, à suivre… » | - |

Kaze est toujours à GAUCHE et regarde à droite ; Taiga est toujours à DROITE et regarde à gauche (la règle des 180°).
La cohérence des personnages tient à trois choses : une fiche par forme (4 fiches), les fiches de transformation
construites à partir de la fiche de base, et chaque image construite à partir du plan 1 et des plans précédents.

## Le budget (avant de dépenser quoi que ce soit)
- **Images : 16** (4 fiches + 12 plans). Elles passent par le Codex CLI connecté à ton compte ChatGPT et prennent
  sur le quota d'images inclus dans ton abonnement (environ 110 par 24 h avec Plus, selon notre usage). Ce n'est pas
  un crédit à l'unité, mais **il faut un abonnement ChatGPT payant** : si tu n'en as pas, cette étape n'est pas gratuite.
  Alternative gratuite : ton propre générateur local (Stable Diffusion / Flux dans ComfyUI) branché via
  `FILM_IMAGE_CMD` (voir `references/image-adapter.md`). La cohérence des personnages n'a pas été testée de cette façon.
- **Animation : 0 €.** WAN 2.2 tourne sur ta carte graphique (environ 2 à 3 min par plan, donc environ 35 min pour 12 plans).
- **Voix et musique : 0 €** si tu prends des voix stock gratuites (HeyGen free) ou ta propre voix, et de la musique libre de droits créditée.
- Je n'ai rien lancé de payant. Aucune image ne sera générée sans ton accord explicite.

`SK` = `skills/ai-animated-short-film-director-consistent-characters-wan-codex`, `F` = `films/kaze-vs-taiga/film.json`

## Étape 1 : installer sur ton PC (Windows 11 + GPU NVIDIA)
1. Python 3.10+ et ffmpeg dans le PATH, puis `pip install -r requirements.txt`.
2. Codex CLI : `npm install -g @openai/codex`, puis `codex login`.
3. ComfyUI portable + nœud ComfyUI-GGUF + les fichiers WAN 2.2 14B (Q5_K_M), en suivant `SK/references/install-wan-comfyui.md`.
   Ce sont des téléchargements gratuits depuis Hugging Face. Ensuite : `set COMFYUI_DIR=C:\...\ComfyUI`.
4. `python -I SK/scripts/film.py F doctor` : toutes les lignes doivent afficher OK. Cette commande ne dépense rien.

## Étape 2 : relire le plan (gratuit)
- `python -I SK/scripts/film.py F status`
- Lis `apercu-prompts-dry-run.txt` et change ce que tu veux dans `film.json` (noms, couleurs, tenues, décor).
- `python -I SK/scripts/film.py F frame --only s05 --dry-run` affiche le prompt exact d'un plan sans rien dépenser.

## Étape 3 : verrouiller le casting (4 images)
`python -I SK/scripts/film.py F cast` crée les fiches dans l'ordre : kaze, kaze_fox (depuis kaze), taiga, taiga_storm (depuis taiga).
**Ouvre chaque fiche.** Si une fiche ne te plaît pas, supprime-la et relance la commande : la fiche refaite
compte comme une image de plus. Les fiches validées ne bougent plus.

## Étape 4 : les images, une par une (12 images)
`python -I SK/scripts/film.py F frame` crée **seulement** la prochaine image manquante, puis s'arrête.
Regarde-la (visages, tenues, gauche/droite, mains, aucun texte) avant de lancer la suivante : une image ratée contamine toutes les suivantes.
Pour refaire un plan : `frame --only s04`. Si la commande sort avec le **code 4**, le quota est atteint : arrête et reprends le lendemain.
À la fin, `sheet` produit `out/frames_sheet.jpg` avec les 12 images côte à côte.

## Étape 5 : animer (gratuit, sur ton GPU)
`python -I SK/scripts/film.py F animate` (lance-le en arrière-plan, compte environ 35 min), puis `clipsheet` pour vérifier.
Pour un plan raté : corrige d'abord le prompt `motion` (voir le tableau « Failure -> fix » dans `director.md`), puis
`animate --only s09 --force`.

## Étape 6 : montage, son, carton de fin
- Ajuste `dur`, `in` et `speed` plan par plan, puis lance `assemble`, qui produit `out/picture.mp4`.
- Son : bruitages d'impacts, souffles sur les mouvements, musique qui se coupe juste avant s09 et revient après s10.
  Mets tout ça dans `audio/cues.json` (modèle : `SK/examples/cues.example.json`), puis lance
  `python -I SK/scripts/mix_audio.py films/kaze-vs-taiga` et refais `assemble`.
- Crédite chaque musique, chaque effet et chaque voix (voir `CREDITS.md`). Pas de voix clonée sans l'accord de la personne.

## Limites honnêtes
- Chaque plan est un seul mouvement de 3 à 5 s tiré d'une image fixe. Il n'y a pas de synchronisation labiale : prends une voix off, pas de dialogue face caméra.
- Les gros combats rapides sont difficiles pour WAN. Les éclairs blancs d'impact, les secousses fortes et les ralentis
  s'ajoutent au montage, pas dans le prompt.
- Ce pipeline a été testé une seule fois (un film de 20 s en 9:16 sur une RTX 5070 Ti). Le 16:9, les 12 plans et les transformations
  n'ont pas encore été testés.
