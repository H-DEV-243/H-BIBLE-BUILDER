import sys, os
sys.path.insert(0, '/tmp')
from helper import rd, wr, add_entry

table = [
 ('H HOME', 'h_home', 'home_rounded, home_filled (barre de navigation, écrans défis)'),
 ('H SEARCH', 'h_search', 'search_rounded (navigation, recherche, personnages, favoris)'),
 ('H LIKE', 'h_like', 'favorite_rounded, favorite, favorite_border(_rounded) (favoris, don)'),
 ('H SETTINGS', 'h_settings', 'settings_rounded (navigation)'),
 ('H MAIL', 'h_mail', 'email_rounded (Contact)'),
 ('H SUN', 'h_sun', 'light_mode_rounded (thème clair, accueil et réglages)'),
 ('H LUNA', 'h_luna', 'dark_mode_rounded (thème sombre, accueil et réglages)'),
 ('H BOOK', 'h_book', 'menu_book_rounded, menu_book, book_outlined, auto_stories_rounded (Traduction, Lecture, notes)'),
 ('H NOTE', 'h_note', 'note_alt_rounded, edit_note_rounded, note_add_rounded (Notes)'),
 ('H HUMAN', 'h_human', 'people_alt_rounded (onglet Personnages), person_outline, person'),
 ('H WIN', 'h_win', 'emoji_events_rounded (onglet Défis)'),
 ('H START', 'h_start', 'star_rounded, star_rate_rounded (Noter l’application, police par défaut)'),
 ('H PUSH', 'h_push', 'notifications_none_rounded, notifications_active_rounded (Notifications)'),
 ('H DOWN', 'h_down', 'file_download_rounded, download_rounded (Importer, enregistrer l’image)'),
 ('H STORE', 'h_store', 'store_rounded, shop_rounded (Play Store)'),
 ('H WORLD', 'h_world', 'language_rounded, public (Site Web)'),
 ('H COLOR', 'h_color', 'palette_rounded, palette_outlined, color_lens_rounded (Apparence, couleurs)'),
 ('H MORE', 'h_more', 'keyboard_arrow_up(_rounded) tel quel ; keyboard_arrow_down(_rounded) tourné de 180°'),
]
doc = "# Icônes H (expérimental)\n\nBibliothèque d'icônes dessinées par Hans (18 SVG, `assets/h_icons/`). Elles ne remplacent **rien** par défaut : un interrupteur **Paramètres › Apparence › Icônes H (expérimental)** les active ou les coupe en direct.\n\n## Comment ça marche\n\n- `lib/config/h_icons.dart` définit un widget `Icon` (mêmes paramètres que celui de Flutter) et la table de correspondance `HIcons.map`.\n- Dans chaque bibliothèque qui dessine des icônes, les imports `package:flutter/material|widgets|cupertino.dart` portent `hide Icon` et `package:h_bible/config/h_icons.dart` est importé : `Icon(Icons.x)` appelle alors notre widget.\n- Réglage coupé (défaut) : rendu Material identique à avant. Réglage actif : si l'icône Material a une correspondance, le SVG est dessiné à la même taille et dans la même couleur (`flutter_svg`, teinte `srcIn`) ; sinon l'icône Material reste.\n- Réglage enregistré dans `shared_preferences` (`use_h_icons`), notifier `AppSettings.useHIcons`.\n- **Pas de conversion en binaire** : les SVG sont lus tels quels par `flutter_svg` (déjà dans le projet).\n\n## Correspondances\n\n| Icône de Hans | Fichier | Icônes Material remplacées |\n|---|---|---|\n"
for a, b, c in table:
    doc += '| %s | `%s.svg` | %s |\n' % (a, b, c)
doc += "\n## Pour tout remplacer plus tard\n\nSupprimer le test `AppSettings.useHIcons` dans `lib/config/h_icons.dart` (toujours dessiner le SVG quand une correspondance existe) et retirer l'interrupteur dans `settings_sections.dart`. Pour ajouter une icône : copier le SVG dans `assets/h_icons/` et ajouter une ligne `a(Icons.x, 'h_nom')` dans `HIcons._build()`.\n"
open('docs/ICONES_H.md', 'w', encoding='utf-8').write(doc)

s, crlf = rd('docs/ai/PROJECT_MAP.md')
row = "| Icônes personnalisées de Hans (test) | `lib/config/h_icons.dart`, `assets/h_icons/*.svg`, `docs/ICONES_H.md` |\n"
key = "| Interface « verre » |"
if row not in s and key in s:
    s = s.replace(key, row + key, 1)
wr('docs/ai/PROJECT_MAP.md', s, crlf)

add_entry('feat',
  "mettre les icônes personnalisées (H_IC_SVG_LIB, 18 SVG) dans le dépôt, SANS remplacer les icônes existantes, avec un bouton dans les paramètres pour les activer (test), puis décider plus tard de tout remplacer.",
  "18 SVG copiés dans `assets/h_icons/` (noms en minuscules, ex. `H HOME.svg` → `h_home.svg`) et déclarés dans `pubspec.yaml` ; nouveau `lib/config/h_icons.dart` (widget `Icon` + table de correspondance Material → icône H) ; réglage `AppSettings.useHIcons` (défaut : coupé) ; interrupteur « Icônes H (expérimental) » dans Paramètres › Apparence ; dans les bibliothèques qui utilisent `Icon(`, les imports flutter portent `hide Icon` et importent `h_icons.dart`.",
  "Hans veut voir les nouvelles icônes dans l'app avant de décider de les adopter partout.",
  "`assets/h_icons/*.svg`, `lib/config/h_icons.dart`, `lib/config/app_settings.dart`, `lib/screens/settings_screen/settings_sections.dart`, `pubspec.yaml`, fichiers qui utilisent `Icon(` (imports), `docs/ICONES_H.md`, `docs/ai/PROJECT_MAP.md`.",
  "`flutter analyze` du projet entier comparé à main : " + open('/tmp/res/compare.txt', encoding='utf-8').read().strip().split('\n')[0] + ". Pas de test sur appareil.",
  "**À tester sur téléphone** : activer l'interrupteur et parcourir l'app (navigation, réglages, favoris, notes, défis). Défaut = comportement identique à avant. Correspondances et plan de remplacement total dans `docs/ICONES_H.md`. Pour annuler : `git revert` du commit « feat(icônes) ».")
