import sys, re
sys.path.insert(0, '/tmp')
from helper import rd, wr, add_entry, now

s, crlf = rd('docs/ICONES_H.md')
s = re.sub(r"\d+ icônes dans `assets/h_icons/`", '21 icônes dans `assets/h_icons/`', s, count=1)
rows = ("| Partager | `h_share.svg` | share(_rounded/_outlined), ios_share(_rounded/_outlined) (Partager le texte) |\n"
        "| Image | `h_image.svg` | image, image_rounded, image_outlined (Partager en image) |\n"
        "| Copier | `h_copy.svg` | content_copy(_rounded/_outlined) (Copier le texte) |\n")
mark = "\n## Tout remplacer plus tard"
if 'h_share.svg' not in s and mark in s:
    s = s.replace(mark, rows + mark, 1)
wr('docs/ICONES_H.md', s, crlf)

s, crlf = rd('docs/ai/CURRENT_STATE.md')
s = re.sub(r"^> Mis à jour : \*\*[^*]+\*\*", '> Mis à jour : **' + now() + ' WAT**', s, count=1, flags=re.M)
s = s.replace('bibliothèque de 18 SVG', 'bibliothèque de 21 SVG', 1)
wr('docs/ai/CURRENT_STATE.md', s, crlf)

verif = open('/tmp/res/compare.txt', encoding='utf-8').read().strip().split('\n')[0]
add_entry('feat',
  "ajouter à la bibliothèque d'icônes H les trois icônes dessinées par Hans : partager, image, copier.",
  "3 SVG ajoutés dans `assets/h_icons/` (`h_share`, `h_image`, `h_copy`, même méthode : `scripts/vectoriser_icone.py`) ; registre `HIcons.specs` passé à 21 icônes ; 12 correspondances Material (share, ios_share, image, content_copy et leurs variantes) ; docs mises à jour.",
  "Les icônes manquantes de la feuille d'actions d'un verset (Copier, Partager, Partager en image).",
  "`assets/h_icons/h_share.svg`, `h_image.svg`, `h_copy.svg`, `lib/config/h_icons.dart`, `docs/ICONES_H.md`, `docs/ai/CURRENT_STATE.md`.",
  "empreintes des 3 SVG vérifiées ; `flutter analyze` comparé à main : " + verif + ". Pas de test sur appareil.",
  "**À tester sur téléphone** avec l'interrupteur Icônes H activé : feuille d'actions d'un verset, galerie. Pour annuler : `git revert` du commit « feat(icônes) ».")
