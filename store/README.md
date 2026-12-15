# Captures Google Play — H-BIBLE

Ce dossier produit les visuels de la fiche Google Play (8 captures 1080×1920 et l'image de présentation 1024×500) à partir de captures brutes du téléphone, puis les envoie sur Google Play via le workflow **[07] STORE — Captures Google Play**.

## Changer une capture
Déposer une nouvelle image PNG avec **le même nom** dans `store/captures/` (GitHub, site web : *Add file → Upload files*). Le workflow se lance tout seul, recompose les visuels et remplace les captures sur Google Play.

Noms attendus : `home.png`, `rouge.png`, `search.png`, `perso.png`, `peri.png`, `notes.png`, `surl.png`, `share.png`. Captures en **mode clair**, 720×1612 (la barre d'état est retirée automatiquement).

## Changer un texte, l'ordre ou le nombre de captures
Modifier `store/screenshots.json` (titres, sous-titres, badges, ordre ; 8 captures au maximum). Mettre `<em>…</em>` autour des mots en bleu. `barre_etat: "uni"` pour une capture dont le haut est flou.

## Lancer à la main
Actions → **[07] STORE — Captures Google Play** → *Run workflow*. Choix `non` (par défaut) : génère seulement les images, à télécharger dans l'artefact `captures-play-store-<nº>`. Choix `oui` : remplace aussi les captures sur Google Play.

## Ce que le workflow touche sur Google Play
- Remplace les **captures téléphone** et l'**image de présentation** de la langue `locale` de `screenshots.json` (`fr-FR`).
- Ne modifie **jamais** les textes (titre, descriptions), l'icône, les versions ni les pistes.
- Utilise le secret `PLAY_STORE_JSON` (le compte de service doit pouvoir gérer la fiche du Play Store).

## Fichiers
- `build_store_assets.py` : générateur (Python + Chromium sans écran). Police Bricolage Grotesque installée par npm pendant le workflow.
- `assets/logo_crop.svg` : logo recadré.
- `captures/` : captures brutes.
- Sortie (non versionnée) : `fastlane/metadata/android/<langue>/images/`.
