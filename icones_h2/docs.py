import sys, re
sys.path.insert(0, '/tmp')
from helper import rd, wr, add_entry, now

table = [
 ('Accueil', 'home', 'home_rounded, home_filled (barre de navigation, écrans défis)'),
 ('Recherche', 'search', 'search_rounded (navigation, recherche, personnages, favoris)'),
 ('Favori', 'like', 'favorite_rounded, favorite, favorite_border(_rounded) (favoris, don)'),
 ('Réglages', 'settings', 'settings_rounded (navigation)'),
 ('Courrier', 'mail', 'email_rounded (Contact)'),
 ('Soleil', 'sun', 'light_mode_rounded (thème clair)'),
 ('Lune', 'luna', 'dark_mode_rounded (thème sombre)'),
 ('Livre', 'book', 'menu_book_rounded, menu_book, book_outlined, auto_stories_rounded'),
 ('Note', 'note', 'note_alt_rounded, edit_note_rounded, note_add_rounded'),
 ('Personne', 'human', 'people_alt_rounded, person_outline, person'),
 ('Trophée', 'win', 'emoji_events_rounded (onglet Défis)'),
 ('Étoile', 'start', 'star_rounded, star_rate_rounded'),
 ('Notification', 'push', 'notifications_none_rounded, notifications_active_rounded'),
 ('Télécharger', 'down', 'file_download_rounded, download_rounded'),
 ('Boutique', 'store', 'store_rounded, shop_rounded (Play Store)'),
 ('Monde', 'world', 'language_rounded, public (Site Web)'),
 ('Couleurs', 'color', 'palette_rounded, palette_outlined, color_lens_rounded'),
 ('Plus', 'more', 'keyboard_arrow_up(_rounded) tel quel ; keyboard_arrow_down(_rounded) tourné de 180°'),
]

doc = """# Bibliothèque d'icônes H

Icônes dessinées à la main par Hans (Inkscape), vectorisées en SVG : 18 icônes dans `assets/h_icons/` (`h_<id>.svg`). Le réglage **Paramètres › Apparence › Icônes H (expérimental)** les active ; sans lui l'app garde les icônes Material. Une galerie (**Bibliothèque d'icônes H**, même page) montre toutes les icônes à 4 tailles.

## Les fichiers SVG

- Tracé « plein cadre » : le `viewBox` est collé au dessin (le tracé touche les 4 bords), côté le plus long = 200 unités, donc une icône peut être plus large que haute.
- `fill="currentColor"` : l'icône prend la couleur demandée par l'app (thème clair/sombre).
- Fichiers compacts (coordonnées entières relatives, 1 à 3 Ko chacun). Ils sont lus tels quels par `flutter_svg`, sans conversion.
- Créés par `scripts/vectoriser_icone.py` (PNG noir sur fond blanc → SVG).

## Dimensionnement

`HIcons.fill` (0,86) dans `lib/config/h_icons.dart` fixe la part du carré occupée par l'icône, pour toute la bibliothèque : les SVG sont plein cadre alors que les icônes Material gardent une marge. Pour une seule icône trop grande ou trop petite : `HIconSpec('id', 'Nom', scale: 0.9)`.

## Utilisation dans le code

- `Icon(Icons.x)` : widget de `lib/config/h_icons.dart` (les imports flutter portent `hide Icon`). Matériel d'origine si le réglage est coupé, icône H si une correspondance existe (`HIcons.map`).
- `HIcon('home', size: 28)` : dessine directement une icône de la bibliothèque, quel que soit le réglage.
- Registre : `HIcons.specs` (id, nom lisible, correction optique), `HIcons.byId`.

## Activation à distance (Firestore)

Comme les autres fonctions (`features` de `config/branding`) : champ booléen `features.h_icons`.

- Absent ou `true` : le réglage et la galerie sont visibles dans Paramètres.
- `false` : le réglage et la galerie disparaissent des Paramètres et l'app redevient en icônes Material, même pour ceux qui l'avaient activé.

Où : Firebase › Firestore (base `config`) › collection `config` › document `branding` › map `features`. Le drapeau est lu par `lib/main.dart` (`AppSettings.featureHIcons`).

## Ajouter une icône

1. Dessiner l'icône, l'exporter en PNG noir sur fond blanc.
2. `python3 scripts/vectoriser_icone.py dessin.png assets/h_icons/h_<id>.svg` (nécessite `pip install potracer pillow numpy`).
3. Ajouter `HIconSpec('<id>', 'Nom')` dans `HIcons.specs`.
4. Si elle remplace une icône Material : une ligne `a(Icons.x, '<id>')` dans `HIcons._build()`.

## Correspondances

| Icône | Fichier | Icônes Material remplacées |
|---|---|---|
"""
for a, b, c in table:
    doc += '| %s | `h_%s.svg` | %s |\n' % (a, b, c)
doc += """
## Tout remplacer plus tard

Supprimer le test `AppSettings.useHIcons` dans le widget `Icon` de `lib/config/h_icons.dart` (toujours dessiner l'icône H quand une correspondance existe) et retirer l'interrupteur dans `settings_sections.dart`. Garder `features.h_icons` comme interrupteur de secours.
"""
open('docs/ICONES_H.md', 'w', encoding='utf-8').write(doc)

s, crlf = rd('docs/ai/PROJECT_MAP.md')
row = "| Bibliothèque d'icônes H (registre, widget, galerie, activation à distance) | `lib/config/h_icons.dart`, `lib/screens/h_icons_gallery_screen.dart`, `assets/h_icons/*.svg`, `scripts/vectoriser_icone.py`, `docs/ICONES_H.md` |\n"
old = re.search(r"^\| Icônes personnalisées de Hans \(test\) \|[^\n]*\n", s, flags=re.M)
key = "| Interface « verre » |"
if old:
    s = s[:old.start()] + row + s[old.end():]
elif row not in s and key in s:
    s = s.replace(key, row + key, 1)
wr('docs/ai/PROJECT_MAP.md', s, crlf)

s, crlf = rd('docs/ai/CURRENT_STATE.md')
s = re.sub(r"^> Mis à jour : \*\*[^*]+\*\*", '> Mis à jour : **' + now() + ' WAT**', s, count=1, flags=re.M)
anchor = "- Mise à jour vers la dernière Flutter stable avec plugins à jour, sans casse.\n"
bullet = "- Icônes H : bibliothèque de 18 SVG plein cadre (`assets/h_icons/`), interrupteur d'essai dans Paramètres › Apparence (coupé par défaut), activation à distance par `features.h_icons` (Firestore `config/branding`). Voir `docs/ICONES_H.md`. À tester sur téléphone.\n"
if anchor in s and 'features.h_icons' not in s:
    s = s.replace(anchor, anchor + bullet, 1)
wr('docs/ai/CURRENT_STATE.md', s, crlf)

verif = open('/tmp/res/compare.txt', encoding='utf-8').read().strip().split('\n')[0]
add_entry('feat',
  "remplacer les 18 icônes H par de nouvelles vectorisations (pas bien avant), les dimensionner correctement, en faire une bibliothèque (registre + galerie) et ajouter une activation à distance via Firestore comme les autres fonctions.",
  "18 SVG remplacés dans `assets/h_icons/` (plein cadre, `viewBox` collé au tracé, compacts, `currentColor`) ; `lib/config/h_icons.dart` réécrit : registre `HIcons.specs`, taille optique unique `HIcons.fill`, widget `HIcon` (usage direct), widget `Icon` inchangé côté appelants ; drapeau `AppSettings.featureHIcons` lu dans `main.dart` depuis `features.h_icons` (défaut true) ; interrupteur et galerie (`h_icons_gallery_screen.dart`) visibles seulement si le drapeau n'est pas coupé ; `scripts/vectoriser_icone.py` pour ajouter des icônes ; documentation `docs/ICONES_H.md` réécrite.",
  "Hans veut des icônes mieux vectorisées et bien dimensionnées, une bibliothèque à enrichir peu à peu, et pouvoir couper l'essai à distance si le rendu ne convient pas.",
  "`assets/h_icons/*.svg`, `lib/config/h_icons.dart`, `lib/config/app_settings.dart`, `lib/main.dart`, `lib/screens/settings_screen.dart`, `lib/screens/settings_screen/settings_sections.dart`, `lib/screens/h_icons_gallery_screen.dart`, `scripts/vectoriser_icone.py`, `docs/ICONES_H.md`, `docs/ai/PROJECT_MAP.md`, `docs/ai/CURRENT_STATE.md`.",
  "empreintes des 18 SVG vérifiées ; `flutter analyze` du projet entier comparé à main : " + verif + ". Pas de test sur appareil.",
  "**À tester sur téléphone** : activer l'interrupteur, parcourir l'app, ouvrir la galerie ; couper `features.h_icons` dans Firestore et vérifier que le réglage disparaît. Taille : ajuster `HIcons.fill` si les icônes paraissent trop grandes ou trop petites. Pour annuler : `git revert` du commit « feat(icônes) ».")
