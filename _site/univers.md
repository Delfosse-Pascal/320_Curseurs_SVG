# Vitralium — 320 vitraux du couchant

## Idée

2076. Les cathédrales ne prient plus : leurs verrières sont devenues des **capteurs de lumière photonique**. Le jour, chaque vitre
avale le coucher de soleil ; la nuit, elle le rejoue, pièce par pièce. Les petits pictogrammes de « l'ère des écrans »
(un trophée, un poisson, un robot, une seringue…) ont été soufflés dans ce verre et sertis dans du **plomb à mémoire de forme**.
Le Vitralium est la nef qui les garde : 320 vitraux à contempler, à démonter, à recomposer.

Le dossier `320_Curseurs_SVG` contient 320 icônes SVG (21 tiroirs `Curseurs_A` → `Curseurs_W`, toutes en `viewBox 0 0 1024 1024`,
3 204 tracés `<path>`, aucune transformation ni dégradé) et 13 musiques. Le contenu devient le décor, au sens propre :
**les contours sombres d'une icône sont son plomb, ses aplats colorés sont son verre**. `vitraux.py` mesure chaque pièce
(rendu réel par Chrome, aire de chaque couleur, part du plomb, empreinte 8 × 8) : ces mesures teintent les cartes,
rangent la carte latente, colorent le curseur et nourrissent la rosace.

## Projection (≈ 50 ans)

| Aujourd'hui | Au Vitralium (2076) |
|---|---|
| Une icône SVG | Un vitrail : chaque `<path>` est une pièce de verre ou un plomb, que l'on peut **éclater** en couches |
| Le fichier « couleur de remplissage » | La couleur du verre, pondérée par l'aire réellement allumée à l'écran |
| Un dossier rangé par lettre | 7 **baies** rangées par la teinte dominante, du verre or au verre violet |
| Une grille de vignettes | Une **rosace** de 320 vitres qui respire avec le spectre de la musique |
| Un éditeur d'icônes | L'**atelier du maître verrier** : on compose une verrière avec des icônes et la lumière la traverse |
| Le curseur système | Une lancette de soleil, dont le verre prend les couleurs de ce qu'elle survole |

## Ambiance

Chaude, recueillie, flamboyante. Une nef au crépuscule : le soleil descend derrière la verrière à mesure que l'on défile,
les rayons traversent la poussière, des braises montent. Le plomb trace partout la même écriture noire et nette.

## Couleurs

**Palette choisie par l'utilisateur : 🌅 Sunset** (réponse « 🌅 Sunset » à la question du §6.0) — orange `#ff7b1c`, corail `#ff5e62`,
rose `#ff8fb8`, violet `#7a3fa3`, fond de nuit « crépuscule » `#1a0a14`. Thème par défaut, de jour comme de nuit. **Aucun bleu imposé.**
La roue des Thèmes propose les **10 palettes** (anneau extérieur) et **20 graines** tirées des couleurs de verre réelles des icônes
(anneau intérieur), chacune en jour et nuit. Fixes : plomb `#1a0a14`, crème `#fff4e6`, or solaire `#ffd27a`.
Contraste bloquant (texte ≥ 7, accent 1 ≥ 4,8, accent 2 ≥ 3,3, bordure ≥ 3) contre le fond, la carte, le voile de lumière (16 %)
et le verre (12 %) teintés par **chacune** des couleurs de verre de la collection.

## Barre fixe et style flamme

Barre fixée en haut dans l'ordre imposé : ⌂ Accueil · Aa Police · ◐ Thèmes · ♫ Musique · ⌘ Console · ⚄ Hasard · ✺ Spectacle.
Chaque bouton est une **lancette** (arc brisé en `clip-path: shape()`, repli `polygon()`) sertie de plomb, verre en dégradé ;
la barre forme une **arcade**. Bord bas en flamme du couchant (orange → corail → rose), lueur des titres, braises des boutons actifs,
étincelles au survol ; couche « braises » dans le shader. Tout s'éteint en P2, mouvement réduit, contraste élevé, couleurs forcées.

## Matières

Verre photonique (aplats saturés, reflets de surface), plomb à mémoire de forme (traits noirs épais, arêtes nettes),
lumière volumique (rayons crépusculaires), poussière et braises dorées.

## Typographie

Police au choix (9), Calligraphie par défaut. Titres décodés lettre à lettre en Bahnschrift : chaque lettre passe par des éclats
de verre taillé (◆ ◇ ◈ ❖ ✦ ✧ ◊ ▲ △) avant de se figer, sans déplacer la mise en page (CLS 0). Chiffres tabulaires pour les télémétries.

## Moteur de lumière (shader « couchant à travers la verrière »)

WebGL2, un triangle plein écran. Dans la lancette du héros : ciel en dégradé de la palette, **disque solaire** qui suit le pointeur
en x et **descend avec le défilement** (le couchant avance), **remplage de rosace** polaire autour du soleil (16 secteurs × anneaux
logarithmiques, plombs sombres), secteur k allumé par la bande k du spectre réel, **rayons crépusculaires** (fbm sur l'angle),
braises qui montent. Hors du héros : voile ≤ 16 % (rayons, braises, flamme basse). Clic : anneau de lumière.
Veille : la rosace tourne lentement. Repli : aurore CSS en lancettes ; mouvement réduit = une image fixe.

## Signature animée

La **coulée de lumière** : à l'allumage, une lancette s'ouvre au centre, la lumière la remplit de bas en haut
(« LUMIÈRE · n / 320 VITRES »), puis le titre « Vitralium » se décode éclat par éclat.

## Curseur unique : « lancette de soleil »

- **Forme** : lancette gothique (arc brisé) de 30 px faite de 3 vitres sous plomb, qui s'incline selon la vitesse.
- **Centre** : disque solaire de 6 px or `#ffd27a`, cerclé de plomb `#1a0a14` puis de crème `#fff4e6`, exactement sur le point visé.
- **Couleur** : les 3 vitres prennent les vraies couleurs de verre de l'icône survolée (par aire) ; ailleurs, la lumière du couchant à la hauteur du pointeur (or → corail → violet).
- **Traînée** : lumière portée — taches elliptiques colorées tous les ~18 px, étirées à l'opposé du soleil, qui pâlissent (canvas, 160 max).
- **Survol** : sertissage — un plomb se dessine autour de la carte visée + reflet du couchant + télémétrie « ◈ Contempler · nom · n pièces · #hex ».
- **Clic** : éclat de soleil — anneau de lumière dans le shader + 8 à 14 losanges de verre qui montent en tournoyant comme des braises.

Comparé aux 11 curseurs de `curseurs.json` (anneau, note, tête de lecture, puce, baguette, pinceau, plume, pipette, diapason,
plaque de Chladni, capsule de givre) : les 6 champs diffèrent de tous ; aucun n'est fait de **plusieurs pièces** colorées
par le contenu survolé ni ne projette de lumière colorée.

## Modules signature (absents du catalogue §11 et des sites précédents)

1. **Éclaté de verre** (fiche de chaque icône) — l'icône est reconstruite à partir de ses vrais tracés (SVG en ligne,
   paquets `verre/bNN.js` chargés à la demande par `<script>`) ; un curseur écarte les pièces en profondeur
   (`translateZ` par couche, rang par `sibling-index()`, repli `--i`), « n pièces · m plombs ». Plomb et verre séparables.
2. **Rosace sonore** (accueil) — les 320 vitres en 6 anneaux (8 + 16 + 32 + 56 + 80 + 128), angle = teinte, anneau = clarté ;
   16 secteurs lumineux pilotés **en temps réel** par les 16 bandes du spectre de la musique (à défaut, par le pointeur-soleil).
   Chaque vitre ouvre sa fiche.
3. **Atelier du maître verrier** (page outil) — composer une verrière (lancette, triplet, quadrilobe) avec des icônes, la lumière
   suit le pointeur derrière le verre, export PNG 1920 × 1080 dessiné par `Path2D` à partir des tracés réels.

## Radar (capacités « futur » employées, toutes avec repli)

| Capacité | Usage | Repli |
|---|---|---|
| `clip-path: shape()` | lancettes du dock, du héros, de la verrière | `polygon()` |
| `sibling-index()` | profondeur des pièces de l'éclaté | `--i` posé en JS |
| `backdrop-filter: url(#verre)` | verre liquide des panneaux | flou simple |
| `scheduler.yield` | carte au clavier construite par tranches | `setTimeout` |
| View Transitions (même document) | changement de thème (« coulée » en arc brisé) | changement direct ; entre pages : inondation |
| `animation-timeline: scroll()/view()` | barre de lecture, révélations, caméra du héros | IntersectionObserver |
| `@starting-style`, `<dialog closedby>` | dialogues | sans animation, clic extérieur |
| `@property` | flamme, couleurs animées | dégradé fixe |
| Custom Highlight API | console | `<mark>` |
| EyeDropper | couleur prélevée à l'écran (mur) | champ couleur |
| `Path2D` (chemins SVG) | atelier et export PNG | aucun : présent dans tous les navigateurs actuels |
| Wake Lock | spectacle | rien |

## Modules retirés du socle Cryothèque (et pourquoi)

| Module | Raison |
|---|---|
| Forge à curseurs | signature de la Cryothèque ; ici on contemple et on démonte, on ne porte pas |
| Sextuors animés | aucune planche dans ce dossier |
| Carotte glaciaire | univers glace ; remplacée par les 7 baies et la rosace |
| croquis, narration, sons d'interface, HUD de veille, inclinaison, capteurs, pupitre | sans usage honnête pour 320 icônes et 13 musiques longues, ou budget 200 Ko |
| ia_locale | pas de texte long à résumer ; modèle à télécharger |
| synesthésie | la couleur vient déjà du verre mesuré ; aucun lien son ↔ image dans la collection |

## Comparaison avec les univers précédents

| Site | Univers | Ce qui diffère ici |
|---|---|---|
| Ambien | ambiances sonores | image d'abord ; lumière solaire et non brume |
| Partitions | salle de concert | nef, verre, plomb ; pas de portées |
| Studio MIDI | séquenceur, papier gravé | pas de pads ni de pistes |
| jQueryscript | magasin de composants | artisanat du verre ↔ électronique |
| Magie | cabinet des merveilles | sacré et lumière réelle ↔ tours et illusions |
| Calligraphe | encre et papier | traits de plomb sur verre coloré, pas d'encre |
| Planche à tracer | cyanotype | bleu de plan ↔ couchant chaud |
| Chromatorium | nuancier, dégradés | la couleur est mesurée sur l'objet, l'objet est la vitre |
| Prisme | dispersion de pages | pas de prisme : transmission de lumière à travers des pièces |
| Phonarium | chambre anéchoïque, Chladni | figures sonores ↔ rosace de vitres pilotée par le spectre |
| Cryothèque | glace, aérogel, curseur porté | froid ↔ chaud ; capsule ↔ lancette en 3 vitres ; on démonte l'icône au lieu de la porter |
| (cire, laser) | bougie, gravure | lumière transmise par le verre, pas émise ni gravée |
