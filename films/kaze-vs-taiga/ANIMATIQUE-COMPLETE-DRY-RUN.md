# Kaze vs Taiga — animatique complète et contrôle dry-run

Branche: `claude/clever-lamport-m031e4`
Décor: Kasumizato, village de montagne au crépuscule.
Format: 16:9, anime 2D cel-shaded.
Personnages: designs canoniques originaux conservés depuis `film.json`.
Kaze reste à gauche, face à droite. Taiga reste à droite, face à gauche.
Issue: match nul. Aucun vainqueur.
 
## Intégration de standoff_10s dans la chronologie

La séquence `standoff_10s` est utilisée comme **ouverture du plan 01** et non comme un plan vidéo supplémentaire. Son timing de 10 secondes est le suivant:
- 0–3 s: plan large sur Kaze à gauche et Taiga à droite, positions complètes visibles.
- 3–7 s: arc lent de caméra, salut martial de Taiga, premiers rubans de vent et étincelles.
- 7–10 s: plan large bas, montée simultanée des deux énergies, sans attaque.

Le plan s01 existant est donc réinterprété comme le départ visuel de cette ouverture longue. Pour éviter de changer le nombre de plans et la logique des identifiants, les scènes s02 à s12 restent dans leur ordre d'origine. Le plan s01 doit être animé à 10 s pour la version avec standoff; les 3.6 s originaux deviennent un extrait de montage ou une version courte alternative. La durée totale augmentera d'environ 6.4 s, à ajuster dans `dur` du montage après validation.

## Les 12 plans — prompts image et vidéo

01. s01 — 4s — Large establishing frame on both rooftops, Kaze left and Taiga right.
   Image prompt: the duel begins: Kaze crouches on the ridge of a rooftop on the left side of the valley and Taiga stands with arms crossed on a rooftop on the right side, facing each other across the central plaza with the giant cedar between them, Kaze's long scarf and Taiga's ponytail already whipping in the wind, lanterns swinging
   Video motion: Wind sweeps through the village: the scarf on the left and the ponytail on the right whip sideways, the paper lanterns swing on their strings, mist rolls from the waterfall, cedar branches sway. Both fighters stay still and stare at each other. The camera slowly pushes in.
   Characters: kaze, taiga

02. s02 — 3s — Medium close-up of Kaze challenging Taiga as teal wind ribbons appear.
   Image prompt: Kaze grins with fierce determination, eyes burning, and points his taped fist straight at his rival in a challenge, his mouth open mid-word, thin teal wind ribbons starting to spiral around his raised forearm (power tier 1), eyes glowing faint teal, looking toward screen right
   Video motion: Fixed camera, static shot. He speaks a short line, his mouth moving, then his grin widens with stubborn confidence. The teal wind ribbons spiral faster around his pointing forearm, his scarf and hair whip in the wind. His head stays still and his face does not change.
   Characters: kaze

03. s03 — 3s — Reverse close-up of Taiga answering with his martial salute and ember sparks.
   Image prompt: Taiga laughs with pure joy, eyes shining with excitement, and gives a calm martial salute with his right fist pressed into his open left palm, his red hand wraps smouldering and shedding orange sparks (power tier 1), his body relaxed in a balanced fighting stance, looking toward screen left
   Video motion: Fixed camera, static shot. He speaks a short line, his mouth moving, laughing, and bows his head slightly over the salute; orange sparks burst from his hand wraps and drift upward. His ponytail flutters. His head stays still and his face does not change.
   Characters: taiga

04. s04 — 4s — First aerial exchange: Kaze's spinning kick meets Taiga's precise parry and counter.
   Image prompt: round one, mid-air above the plaza: Kaze flying in from the left throws a wild spinning kick wrapped in teal wind ribbons, Taiga flying in from the right calmly deflects it with a precise open-palm parry of his sparking left hand while his right fist is already counter-punching toward Kaze's guard, a bright impact flash between them, roof tiles exploding upward below
   Video motion: Taiga's parry redirects the kick and his counter-punch lands on the crossed steel forearm guards: a shockwave ring of wind and sparks bursts outward, roof tiles fly. Kaze is knocked back quickly to the left, spinning, and Taiga drifts back to the right smiling. Handheld camera shake on the hit.
   Characters: kaze, taiga

05. s05 — 4s — Kaze slides back on the red bridge and opens his second-tier wind wings.
   Image prompt: Kaze slides backwards on one knee along the red bridge, bruised and wiping his lip with his thumb, grinning stubbornly instead of giving up, as power tier 2 erupts: two translucent teal wings of swirling wind are bursting open from his back, his scarf lifting and glowing, eyes glowing teal
   Video motion: He pushes himself back up to his feet with a stubborn grin as the two wind wings spread wide and beat once, blowing mist and dust away from him; his scarf rises and glows; small debris swirls around him. The camera slowly pushes in.
   Characters: kaze

06. s06 — 4s — Taiga powers up with magma cracks, burning ponytail and heat under his feet.
   Image prompt: Taiga stands in the cracked stone plaza laughing with delight, eyes wide and shining, rolling one shoulder as he settles into a low balanced stance, as power tier 2 erupts: glowing orange magma crack lines spread up his arms from his fists, his crimson ponytail catches fire, steam hisses up from the stones under his bare feet
   Video motion: He laughs and sinks into his stance; the magma cracks glow brighter and spread higher up his arms, his burning ponytail flickers, steam and embers rise around him, the stones under his feet glow red. Fixed camera.
   Characters: taiga

07. s07 — 4s — Second exchange around the cedar: Kaze's lantern feint is read and countered.
   Image prompt: round two around the giant cedar, Kaze's trick: with one beat of his teal wind wings Kaze has torn a whole string of glowing paper lanterns loose and hurled it like a whip across Taiga's face as a screen, while Kaze himself dives from the upper left behind it knee-first; Taiga, burning ponytail and magma-cracked arms, grins because he has read the trick and is already swinging a glowing shin upward to meet the knee, bark and leaves bursting off the trunk
   Video motion: The lantern string whips past Taiga's face; he ducks under it laughing and his shin meets Kaze's diving knee: a burst of teal wind and orange embers explodes between them, lanterns, bark and leaves scatter, both bodies recoil. Handheld camera shake on the hit.
   Characters: kaze, taiga

08. s08 — 3s — Kaze's Storm Hawk final-form close-up, preserving his exact face and costume.
   Image prompt: power tier 3: Kaze in his final Storm Hawk form, close on his face under the hawk-shaped wind visor, eyes glowing pure white-teal, a fresh scrape on his cheek, jaw set in calm unbreakable determination, a small confident smile, mouth slightly open mid-word, the edges of his four wind wings framing his head, looking toward screen right
   Video motion: Fixed camera, static shot. The wind swirls around his face and the visor glows brighter. He says one short line. His head stays still and his face does not change.
   Characters: kaze_final

09. s09 — 3s — Taiga's Obsidian Volcano final-form close-up, preserving his chipped tooth and costume.
   Image prompt: power tier 3: Taiga in his final Obsidian Volcano form, close on his face, eyes glowing molten orange, the widest happiest grin of the whole fight showing his chipped tooth, laughing with his mouth open, magma cracks on his neck, the floating obsidian shards behind his shoulders, his flaming ponytail, looking toward screen left
   Video motion: Fixed camera, static shot. He laughs out loud with joy, embers and heat haze pour upward around him, the obsidian shards behind him orbit slowly, the magma cracks pulse brighter. His head stays still and his face does not change.
   Characters: taiga_final

10. s10 — 4s — Final simultaneous cross-counter, teal wind and orange magma colliding.
   Image prompt: the final blow, a perfect cross-counter in mid-air above the plaza: Storm Hawk Kaze from the left drives his right fist with a long pointed lance of teal wind wrapped along his forearm, Obsidian Volcano Taiga from the right drives his armoured magma fist with textbook form, their arms crossing so that each fist is about to strike the other's cheek at exactly the same moment, Kaze's face fiercely determined, Taiga's face grinning
   Video motion: Both fists land at the same instant: teal wind and orange magma explode outward into a single sphere of white light that swallows both fighters, debris and lanterns blast away. Strong camera shake.
   Characters: kaze_final, taiga_final

11. s11 — 3s — Wide view of the split teal-orange light dome and shockwave over Kasumizato.
   Image prompt: a giant dome of white light split into a teal half and an orange half swelling up from the central plaza of the village, a shockwave ring racing over the rooftops, lanterns torn from their strings, the waterfall spray blown sideways
   Video motion: The two-coloured dome swells and the shockwave ring races outward over the rooftops, lanterns fly away, mist and dust are blown outward toward the camera. Fixed camera.
   Characters: aucun personnage visible

12. s12 — 5s — Aftermath: both return to normal, back-to-back, laughing and bumping fists.
   Image prompt: the draw: in a shallow smoking crater, Kaze and Taiga, both back to their normal forms, clothes torn and dusty, each with a matching bruise on the cheek, sit slumped back to back, Kaze on the left and Taiga on the right, both laughing tiredly and raising one fist over their shoulder toward each other, the fists about to bump
   Video motion: Their raised fists bump together gently and both laugh, shoulders shaking. Lantern papers and dust drift down slowly, thin smoke rises from the crater. Gentle handheld drift, the camera slowly pushes in.
   Characters: kaze, taiga


## Verrouillage de la cohérence visuelle

- **Kaze normal:** cheveux courts teal avec une longue mèche, yeux ambre, cicatrice blanche sur le nez, longue écharpe blanche, tunique sans manches gris charbon avec ceinture teal, protège-bras d'acier, pantalon sombre et tabi.
- **Kaze final — Storm Hawk:** même visage, cicatrice et vêtements; visière de vent blanc-teal, quatre ailes de vent translucides et écharpe devenue ruban lumineux.
- **Taiga normal:** épaules larges, queue-de-cheval cramoisie, dent ébréchée, gi blanc sans manches à bord rouge, ceinture noire, bandes rouges aux mains, pieds nus.
- **Taiga final — Obsidian Volcano:** même visage, dent et vêtements; plaques d'obsidienne, fissures magma orange, queue-de-cheval enflammée et éclats d'obsidienne en orbite.
- Même rendu anime 2D, encrage net, ombrage cel deux tons, lumière ambre de crépuscule, brume bleu-gris.
- Exactement deux combattants lorsqu'ils sont visibles; aucun clone, bandeau, emblème, logo ou texte intégré.
- Aucun changement de côté écran : Kaze gauche, Taiga droite.
- Le final est un match nul.

## Contrôle des prompts vidéo existants

Fichier source: `out/video_jobs.json` et `out/video_jobs.md`.
Résultat de vérification précédente: 12 jobs s01–s12, prompts de mouvement associés à chaque plan, avec suffixe de performance des personnages et style d'animation commun.
Les images de départ `frames/s01.png` à `frames/s12.png` sont absentes (`image_exists: false`); les vidéos ne doivent pas être lancées.
Les images PNG de personnages dans `cast/` sont aussi à produire avant la création des images de plans.
 
## Aperçu

Ce fichier est un storyboard textuel complet, pas une planche d'images. Le vrai rendu `out/frames_sheet.jpg` nécessite les 12 PNG de `frames/`. En mode dry-run, seuls les prompts et commandes d'image sont affichés; aucun PNG ne peut être produit sans appeler un moteur d'image.
 
## Consigne de sécurité budgétaire

Aucune commande `cast`, `frame`, `animate`, aucun appel d'API vidéo et aucune génération payante ne sont exécutés ici. Ce document et le fichier de dry-run servent de préparation uniquement.
