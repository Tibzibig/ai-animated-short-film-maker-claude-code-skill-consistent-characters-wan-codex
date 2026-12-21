# Kaze vs Taiga, épisode 1 : « Le duel sans vainqueur »

Épisode d'anime de 16:9, d'environ 38 s : 12 plans de 2 à 3,6 s, plus 2 s de carton de fin.
Il y a deux rivaux, trois paliers de puissance chacun, trois échanges, des dialogues, et le combat finit sur un match nul.

> **Personnages originaux.** Kaze, Taiga et le village de Kasumizato sont des créations originales : designs,
> pouvoirs et noms sont à toi. Ils ne reprennent ni personnages, ni transformations, ni lieux d'une franchise existante.

## Où on en est (0 crédit dépensé)
| Étape | Statut |
|---|---|
| Outils Python (Pillow, numpy), ffmpeg | OK (`doctor`) |
| Plan du réalisateur `film.json` (12 plans, 4 fiches de personnages) | écrit et vérifié (`status`) |
| Les 16 prompts d'image (`apercu-prompts-dry-run.txt`) | générés en dry-run, rien n'a été envoyé |
| Codex CLI (images) | **à installer chez toi** |
| ComfyUI + WAN 2.2 (animation) | **à installer chez toi** (il faut un GPU NVIDIA, de préférence 16 Go) |

## Les personnages (designs originaux, faciles à reconnaître)
| | Kaze, ninja du vent (toujours à GAUCHE) | Taiga, artiste martial du feu (toujours à DROITE) |
|---|---|---|
| Silhouette | mince ; cheveux sarcelle avec une mèche ; cicatrice blanche sur le nez ; très longue écharpe blanche ; protège-bras en acier | carré d'épaules ; queue de cheval cramoisie ; dent ébréchée ; gi blanc sans manches avec bandes rouges aux mains |
| Couleur signature | sarcelle et cyan (vent) | orange magma et noir obsidienne |
| Palier 1 | **Lames de vent** : rubans de vent autour des avant-bras, yeux sarcelle | **Poings de braise** : bandes qui fument, étincelles |
| Palier 2 | **Ailes du vent** : deux ailes de vent dans le dos, l'écharpe brille | **Cœur de lave** : fissures de magma sur les bras, la queue de cheval prend feu |
| Palier 3 | **Faucon-Tempête** : visière de vent en tête de faucon, 4 ailes, yeux blancs (fiche dédiée) | **Volcan d'obsidienne** : armure de roche volcanique, éclats d'obsidienne en flottaison, yeux de lave (fiche dédiée) |

Décor : **Kasumizato**, un village ninja de montagne inventé et évacué (toits en terrasses, cascade, cèdre géant, pont laqué rouge, lanternes).
Il n'y a ni bandeau, ni emblème de clan, ni visage sculpté sur les falaises.

## Le découpage, les dialogues et les sons
| Plan | Taille | Action | Palier | Dialogue | Sons |
|---|---|---|---|---|---|
| s01 | très large | face-à-face sur les toits, le vent se lève | 0 | - | vent, lanternes, cloche |
| s02 | MCU | Kaze sourit, vent autour du bras | K1 | Kaze : « Ça fait des années que j'attends ce jour. » | sifflement de vent |
| s03 | MCU | Taiga rit, poing dans la paume, étincelles | T1 | Taiga : « Alors ne me déçois pas ! » | craquement, braises |
| s04 | large | **Round 1** en plein vol : coup de poing de braise contre garde de vent | 1 / 1 | cris d'effort | impact, tuiles, onde de choc |
| s05 | moyen | Kaze glisse sur le pont, ses ailes s'ouvrent | **K2** | « Deuxième palier… Ailes du vent ! » | grondement, battement d'ailes |
| s06 | moyen | Taiga s'embrase, les pavés fument | **T2** | « Enfin ! Ça devient intéressant ! » | lave, vapeur |
| s07 | large, cadre penché | **Round 2** autour du cèdre : genou contre tibia | 2 / 2 | - | kiai, écorce qui éclate |
| s08 | gros plan | Kaze en Faucon-Tempête | **K3** | « Dernier palier. Voici tout ce que j'ai. » | cri de faucon, basse |
| s09 | gros plan | Taiga en Volcan d'obsidienne | **T3** | « Moi aussi !! » | rugissement volcanique |
| s10 | large, profil | **Coup final** : double contre croisé simultané, chaque poing touche la joue de l'autre | 3 / 3 | « Lance du Faucon ! » et « Poing du Volcan ! » en même temps | ½ s de silence, puis double impact |
| s11 | très large | dôme de lumière mi-sarcelle mi-orange au-dessus du village | - | - | grondement, puis silence |
| s12 | moyen, à deux | revenus à la normale, dos à dos, même bleu sur la joue, ils se tapent le poing | 0 | « … Match nul ? » / « Match nul. La prochaine fois, je gagne. » / « Compte là-dessus. » | braises, rires, musique |
| fin | carton | « MATCH NUL. » | | | |

Tout cela est aussi rangé dans `film.json`, dans les champs `dialogue`, `sfx` et `tiers`. `film.py` ignore ces champs : ils servent au montage son.

**Continuité :**
- **Gauche/droite :** Kaze reste à gauche et Taiga à droite dans tous les plans.
- **Fiches de référence :** les fiches de base (paliers 0 à 2) et les fiches finales (palier 3) sont jointes à chaque image où le personnage apparaît.
- **Paliers 1 et 2 :** ce ne sont que des effets ajoutés sur la fiche de base. Le personnage reste le même.
- **Image d'ancrage :** chaque image s'appuie sur le plan 1 (décor et lumière) et sur les plans juste avant.
- **Égalité :** l'égalité se voit à l'image (contre croisé parfaitement symétrique, même bleu sur la joue) et s'entend au dialogue.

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
`python -I SK/scripts/film.py F cast` crée les fiches dans l'ordre : kaze, kaze_final (depuis kaze), taiga, taiga_final (depuis taiga).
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
- Son : bruitages d'impacts, souffles sur les mouvements, musique qui se coupe juste avant s10 et revient sur s12.
  Mets tout ça dans `audio/cues.json` (modèle : `SK/examples/cues.example.json`), puis lance
  `python -I SK/scripts/mix_audio.py films/kaze-vs-taiga` et refais `assemble`.
- Crédite chaque musique, chaque effet et chaque voix (voir `CREDITS.md`). Pas de voix clonée sans l'accord de la personne.

## Limites honnêtes
- Chaque plan est un seul mouvement de 3 à 5 s tiré d'une image fixe. Une « chorégraphie complexe » se construit donc au montage :
  un coup par plan, raccords sur le mouvement, sons qui arrivent un peu avant l'image. Avec 12 plans, on a 3 échanges.
  Pour un combat plus long, il faut plus de plans, et chaque plan coûte une image de plus.
- **Pas de synchronisation labiale.** Les bouches bougent (« mouth moving »), comme en animation limitée japonaise, mais sans caler exactement
  les syllabes. Les répliques sont donc courtes et posées sur des gros plans, et le reste se fait en voix hors champ ou en cris.
- Les voix : ta voix, celle d'amis consentants, ou des voix stock gratuites. Pas de clonage d'un doubleur.
- Les gros combats rapides sont difficiles pour WAN. Les éclairs blancs d'impact, les secousses fortes et les ralentis
  s'ajoutent au montage, pas dans le prompt.
- Ce pipeline a été testé une seule fois (un film de 20 s en 9:16 sur une RTX 5070 Ti). Le 16:9, les 12 plans, les transformations
  et les dialogues n'ont pas encore été testés.
