# Vitralium — 320 vitraux du couchant

Site statique hors-ligne construit à partir du dossier `320_Curseurs_SVG` : 320 icônes SVG et 13 musiques.
Dépôt : https://github.com/Delfosse-Pascal/320_Curseurs_SVG

## Présentation

Le site imagine une nef de 2076 dont les verrières gardent les pictogrammes de « l'ère des écrans ».
Chaque icône y est lue comme un vitrail : ses tracés sombres sont le **plomb** (342 tracés), ses aplats colorés le **verre** (2 862 tracés).
Les 320 vitraux sont rangés en 7 baies selon la teinte dominante de leur verre. Le concept complet est décrit dans `_site/univers.md`.

## Objectif

- Parcourir, rechercher et contempler les 320 icônes, avec les noms d'origine traduits en français.
- Démonter une icône pièce par pièce, composer une verrière avec plusieurs icônes, écouter les 13 musiques.
- Rester un site de fichiers : il s'ouvre en double-clic, sans serveur, sans réseau.

## Fonctionnalités

- **Accueil** (`index.html`) : façade en triptyque (vitrail central, deux lancettes de chiffres), « Lire un vitrail en trois leçons », rosace sonore, vitrail du jour, portes des baies et des salles,
  « La nef des vitraux » (recherche, filtre par baie, 8 tris, couleur avec ⌖ Prélever à l'écran).
- **7 baies** (`pages/baie-1.html` … `baie-7.html`) : I bleu azur, II glycine, III mauve, IV corail, V caramel, VI vert jade, VII grisaille et plomb.
- **Carte des empreintes** (`pages/carte.html`) : les 320 vitraux placés par ressemblance (analyse en composantes principales, 66 % de l'information gardée), légende des axes calculée, zoom, déplacement, liste au clavier.
- **Atelier du maître verrier** (`pages/verrier.html`) : gabarits Lancette, Triplet, Quadrilobe ; remplissage au hasard ; export PNG 1920 × 1080.
- **Salle d'écoute** (`pages/ecoute.html`) : 13 morceaux (2 h 06 min), rosace spectrale à 16 pétales par morceau, onde cliquable.
- **Lecteur en fenêtre** (`_site/musique.html`, « Platine ») : la musique continue d'une page à l'autre.
- **Trois modules propres au site** : Éclaté de verre (onglet de la fiche d'un vitrail), Rosace sonore (accueil, 16 secteurs pilotés par le spectre de la musique ou, en silence, par le pointeur), Atelier du maître verrier.
- **Curseur « lancette de soleil »** : 3 vitres sous plomb qui prennent les couleurs de l'icône survolée, disque solaire de 6 px sur le point visé.
- **Moteur de lumière** (`_site/lumiere.js`) : shader « couchant à travers la verrière » (rosace dans le vitrail du héros, vitrerie en losanges révélée par la lumière ailleurs) ; repli en aurore CSS.
- Allumage au premier affichage de l'accueil (une fois par session), veille « nocturne » après 75 s sans action sur l'accueil, spectacle plein écran.
- Garde-fou de fluidité : paliers P0 à P3 selon les images par seconde ; au palier P3, les effets sont réduits.

## Technologies

- HTML, CSS et JavaScript sans framework, sans étape de build, sans `fetch`, sans `type="module"` : tout est lisible en `file://`.
- Données chargées par `<script>` : `_site/donnees.js`, `_site/ambiances.js`, et à la demande `_site/verre/b*.js` (tracés) et `_site/spectres/p*.js` (spectres, 20 trames/s × 16 bandes).
- WebGL2 pour le moteur de lumière, `Path2D` pour l'export de l'atelier.
- Génération en Python (`numpy`, `Pillow`), mesures audio avec `ffprobe`/`ffmpeg`, rendu des SVG et tests avec Chrome headless piloté par Node (CDP).

## Organisation des fichiers

```
320_Curseurs_SVG/
├── index.html              accueil
├── pages/                  baie-1…7, carte, verrier, ecoute (.html)
├── _site/
│   ├── site.js  site.css   socle : dock, console, roue des thèmes, curseur, polices
│   ├── effets.js           modules (éclaté, rosace, atelier, carte, spectacle, veille…)
│   ├── lumiere.js          moteur WebGL2 et repli aurore
│   ├── capacites.js        détection des capacités du navigateur (classes cap-*)
│   ├── capacites.json      relevé du Chrome de test
│   ├── ambiances.js        thèmes et polices (généré)
│   ├── donnees.js          données des vitraux et des musiques (généré)
│   ├── musique.html  lecteur.js  platine.js   lecteur en fenêtre
│   ├── generer.py          générateur du site
│   ├── vitraux.py  vitraux.mjs  medias.py              mesures (cache)
│   ├── univers.md          concept, palette, curseur, modules
│   ├── verre/  spectres/   données générées, chargées à la demande
│   ├── cache/              mesures des SVG et des MP3
│   └── tests/              banc de test et captures
├── Curseurs_SVG/           320 SVG en 21 dossiers (Curseurs_A … Curseurs_W)
└── musique/                13 MP3
```

## Ce que contient le dépôt GitHub

Le dépôt n'est **pas** le site complet. Le `.gitignore` est une **liste blanche** : seuls les fichiers texte
(`.html`, `.htm`, `.css`, `.js`, `.json`, `.md`, `.txt`, `.py`) de la racine et des sous-dossiers directs sont versionnés.

- **Aucun média** : ni SVG, ni MP3, ni images (PNG, JPG). `Curseurs_SVG/` et `musique/` restent sur le disque.
- **Profondeur 1** : `dossier/fichier` est versionné (`pages/baie-1.html`, `_site/site.js`), `dossier/sous-dossier/fichier` ne l'est pas.
  Restent donc sur le disque : `_site/tests/` (le banc), `_site/cache/`, `_site/verre/`, `_site/spectres/`.
- Hors liste blanche à la profondeur 1 : `_site/vitraux.mjs` (extension `.mjs`), `_site/medias.log`.

Conséquence : une copie du dépôt n'affiche ni les vitraux, ni l'éclaté, ni la musique, ni les spectres.
**Le site complet s'ouvre depuis le dossier local**, qui contient les médias, les données générées et le banc de test.

## Utilisation

1. Ouvrir `index.html` en double-clic. Aucun serveur n'est nécessaire. Le site est testé avec Chrome (`_site/capacites.json`).
2. Pour le lecteur ♫ : **autoriser les fenêtres pop-up** pour ce fichier. Le lecteur s'ouvre dans une fenêtre nommée
   `lecteurPascal` (460 × 760). Si le navigateur la bloque, le site affiche « Autorisez les fenêtres pop-up… ».
3. Cliquer un vitrail ouvre sa fiche ; l'onglet « Éclaté » le démonte pièce par pièce.

## Barre de commandes

Fixée en haut, dans cet ordre : **⌂ Accueil · Aa Police · ◐ Thèmes · ♫ Musique · ⌘ Console · ⚄ Hasard · ✺ Spectacle**.

- **Aa** passe à la police suivante (9 : Calligraphie par défaut, Georgia, Segoe UI, Cambria, Palatino, Trebuchet, Garamond, Verdana, Consolas).
- **◐** ouvre la roue des thèmes ; **♫** le lecteur en fenêtre ; **⌘** la console ; **⚄** un vitrail au hasard ; **✺** le spectacle plein écran.
- Le menu propose aussi **✦ Mes sites** (galaxie des autres sites, voir « Informations utiles »).

## Console et raccourcis

La console (⌘, **Ctrl+K** ou **/**) cherche un vitrail, une musique, un numéro (`42`) ou une couleur (`#ff7b1c` : vitraux de verre le plus proche).
Une faute de frappe est tolérée sur les mots de 5 lettres ou plus. Les 8 derniers choix sont proposés en tête.

Commandes : `nuit`, `jour`, `auto`, `thèmes`, `hasard`, `musique`, `accueil`, `carte`, `atelier`, `rosace`, `écoute`, `spectacle`,
`veille`, `caméléon`, `mes sites`, plus une commande par baie, par famille (`famille …`), par thème (`thème …`) et par police (`police …`).

| Où | Touches |
|---|---|
| Partout | Ctrl+K (ou Cmd+K) ouvre/ferme la console ; `/` l'ouvre hors d'un champ de saisie |
| Console | ↑ ↓ choisir, Entrée lancer, Échap fermer |
| Roue des thèmes | flèches, Début, Fin |
| Fiche d'un vitrail | ← → vitrail précédent / suivant |
| Rosace sonore | flèches, Page préc. / Page suiv. (± 16), Début, Fin, Espace ouvre la fiche |
| Carte | `+` / `-` zoom, flèches pour se déplacer |
| Atelier | flèches choisir la baie de la verrière, Suppr ou Retour arrière la vider, Entrée aller aux résultats |
| Spectacle | ← → image précédente / suivante, Espace pause |
| Onde (salle d'écoute) | ← → ± 5 s |
| Ruban des vitraux | ← →, Début, Fin |

Le lecteur en fenêtre répond aux touches multimédia (Media Session) quand le navigateur les prend en charge.

## Palette et thèmes

- Palette par défaut **Sunset** : orange `#ff7b1c`, corail `#ff5e62`, rose `#ff8fb8`, violet `#7a3fa3`, fond de nuit « crépuscule » `#1a0a14`.
- Couleurs fixes de l'univers : plomb `#1a0a14`, crème `#fff4e6`, or solaire `#ffd27a`.
- La roue propose **30 thèmes** : les 10 palettes (Inferno, Volcan, Néon futuriste, Océan, Nature, Royal, Glacial, Sunset, Élégance, Galaxie)
  et 20 « graines » tirées des couleurs de verre des icônes, chacun en **jour** et en **nuit**.
- Mode **nuit** par défaut ; `jour`, `nuit` ou `auto` (suit le système) depuis la console.
- **Caméléon** (coupé par défaut) : chaque baie prend la graine qui y domine.
- Le contraste de chaque thème est contrôlé par `generer.py` contre le fond, la carte, le voile de lumière et le verre ; un échec arrête la génération.

## Régénération

Depuis la racine du dossier local :

```
python _site/generer.py                     # tout, inscription dans la bibliothèque comprise
python _site/generer.py --sans-inscription  # sans inscription
```

- Seule option : `--sans-inscription`. Sans elle, le script écrit aussi `_site/site.json`, `_site/apercu.jpg`,
  met à jour `curseurs.json` dans `../11111111/_Bibliotheque_Sites/` et lance `actualiser_sites.py` s'il existe.
- Écrit : `index.html`, `pages/*.html`, `_site/ambiances.js`, `_site/donnees.js`, `_site/spectres/p*.js`, `_site/verre/b*.js`, `_site/musique.html`.
- Lit les SVG et les MP3 **sans jamais les modifier**, au travers des caches de `_site/cache/` :
  absents, ils sont recalculés par `vitraux.py` (Node + Chrome, Pillow) et `medias.py` (`ffprobe`, `ffmpeg`).
- Code de sortie 1 si le contrôle de contraste échoue.

## Tests

Le banc est dans `_site/tests/`, **qui n'est pas sur GitHub** : il se lance depuis le dossier local.
Prérequis : **Node 22+** (WebSocket natif) et **Chrome** installé dans `C:\Program Files\Google\Chrome\Application\chrome.exe` (chemin fixé dans `cdp.mjs`).

```
node _site/tests/banc.mjs tout          # ou : socle, modules, reduit, contraste, optique, perf, a11y, horsligne, retouches, capacites
node _site/tests/fumee.mjs              # erreurs JS sur chaque gabarit de page
node _site/tests/vues.mjs               # captures de contrôle (préfixe j-)
node _site/tests/capacites.mjs          # relevé des capacités, réécrit _site/capacites.json
PYTHONIOENCODING=utf-8 python _site/tests/verifier_liens.py   # liens file:// (bibliothèque standard)
```

- Sans argument, `banc.mjs` lance `tout` : Chrome en ligne, puis un Chrome hors-ligne à la fin (au plus 2 Chrome à la fois).
- Le mode `capacites` rejoue `socle` et `modules` dans un Chrome sans WebGL, avec les API détectées retirées.
- Résultats et captures : `_site/tests/captures/` (`resultats-<mode>.json`). Code de sortie 1 au moindre échec.
- `BANC_GPU=logiciel` force le rendu logiciel (SwiftShader) au lieu de la carte graphique.

## Capacités du navigateur et replis

`_site/capacites.js` pose une classe `cap-*` sur `<html>` par capacité détectée. Une capacité absente retire un effet, jamais une fonction.

| Capacité | Usage | Repli |
|---|---|---|
| WebGL2 | moteur de lumière | aurore CSS (aussi si contexte refusé ou perdu, shader refusé, contraste renforcé, couleurs forcées, palier P3) |
| View Transitions | changement de thème (fondu depuis le point cliqué) | changement direct |
| `animation-timeline: scroll()/view()` | révélations, barre de lecture | IntersectionObserver |
| `clip-path: shape()` | lancettes (arc brisé exact) | `polygon()` |
| `sibling-index()` | profondeur des pièces de l'éclaté | variable `--i` |
| `backdrop-filter: url(#verre)` | verre liquide des panneaux | flou simple |
| `<dialog closedby>` | fermeture par clic extérieur | gérée en JavaScript |
| `@starting-style` | entrée des dialogues | sans animation |
| Popover | calque du curseur au-dessus des dialogues | pas de calque supérieur |
| Custom Highlight API | lettres trouvées dans la console | `<mark>` |
| `scheduler.yield` | carte au clavier construite par tranches | `setTimeout` |
| EyeDropper | ⌖ Prélever à l'écran (nef des vitraux) | bouton masqué, champ couleur |
| Wake Lock | spectacle | aucun |
| Media Session | touches multimédia du lecteur | aucun |
| `Path2D` | export PNG de l'atelier | pas de repli prévu |

Le relevé du Chrome de test (Chrome 159, `file://`) est dans `_site/capacites.json`.
Mouvement réduit : lumière figée sur une image, ni allumage ni veille.

## Configuration

- `_site/generer.py` : `PALETTE = "sunset"`, `PAR_PAGE = 50` (vitraux par baie au plus), `NB_GRAINES = 20`,
  `MODULES` (modules activés ou écartés), titres français des icônes (`TITRES_BRUT`). Relancer la génération après modification.
- Stockage local du navigateur (`localStorage`) : `ambiance`, `mode`, `police`, `cameleon`, `console`, `lecture`, `piste`, `volume`.
- Réglages de test : `garde-fou` = `non` coupe le garde-fou de fluidité ; `radar-coupe` = `oui` désactive toutes les capacités détectées.
- `medias.py` cherche `ffprobe`/`ffmpeg` dans le `PATH`, puis dans `C:\ffmpeg\bin` et `C:\Program Files\ffmpeg\bin` (entre autres).

## Informations utiles

- Les médias d'origine ne sont jamais modifiés, ni par le site, ni par les scripts.
- « ✦ Mes sites » lit `../11111111/_Bibliotheque_Sites/sites.js`, hors du dossier ; s'il manque, la galaxie affiche
  « Registre des sites introuvable ».
- Les 21 dossiers d'icônes vont de `Curseurs_A` à `Curseurs_W` (sans J ni Q) ; toutes les icônes sont en `viewBox 0 0 1024 1024`.
- Le dossier `musique/` pèse environ 257 Mo : c'est la principale raison de garder les médias hors du dépôt.
