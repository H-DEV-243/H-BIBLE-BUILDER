# Workflows

Dépôt exclusivement consacré aux builds et publications de H-BIBLE (`com.h.h_bible`). Le code de l'application est dans `H-DEV-243/H_BIBLE`. Les opérations ponctuelles de maintenance sont gérées dans [H-BIBLE-OPERATIONS](https://github.com/H-DEV-243/H-BIBLE-OPERATIONS).

| Workflow | Rôle | Déclenchement |
|----------|------|---------------|
| `[04] ANDROID — Build AAB / Piste interne` (`release_android_aab.yml`) | Compile l'AAB (Flutter 3.50.1, Java 21), régénère les `.bin`, lit la version dans Firestore, envoie sur la piste **interne** via Fastlane | Push sur `main` touchant `android/**`, `lib/**`, `pubspec.yaml`, `trigger_build.txt` ou ce workflow ; manuel |
| `[06] PLAY STORE — Promotion et production` (`release_playstore.yml`) | Gestion des versions : promouvoir interne → production (confirmation `PUBLIER`), passer à 100 %, arrêter le déploiement, lister les versions | Manuel uniquement |
| `[03] ANDROID — Build APK` (`release_android.yml`) | Build Android (rôle exact à confirmer) | À confirmer |
| `[05] PLAY STORE — Bibliothèque des versions` (`library_playstore.yml`) | Mise à jour de `PLAY_LIBRARY.md` (liste des versions Google Play) — à confirmer | À confirmer |
| `[02] WEB — Compilation et déploiement` (`deploy_web.yml`) | Compile Flutter Web (3.50.1), régénère les `.bin`, génère les aperçus SEO, crée `_redirects` et `_headers`, vérifie les limites Cloudflare (25 Mio/fichier, 20 000 fichiers) puis déploie sur **Cloudflare Pages** (projet `hbible`). Remplace Firebase Hosting (quota de bande passante dépassé) | Push sur `main` touchant `web/**`, `lib/**`, `pubspec.yaml`, `trigger_build.txt` ou ce workflow ; manuel |
| `[01] FIREBASE — Synchronisation Firestore` (`auto_sync_firestore.yml`) | Synchronisation Firestore — à confirmer | Manuel uniquement |
| `[07] STORE — Captures Google Play` (`store_listing.yml`) | Compose les 8 captures et l'image de présentation (`store/`, police Bricolage Grotesque) puis les envoie sur la fiche Google Play via `fastlane supply` (images seulement, jamais les textes). Voir `store/README.md` | Push sur `main` touchant `store/captures/*.png`, `store/screenshots.json`, `store/build_store_assets.py` ou `store/assets/**` ; manuel (choix d'envoi oui/non) |
| `[08] FIREBASE — Diagnostic FCM HTTP v1` (`diagnose_fcm_http_v1.yml`) | Vérifie le secret `FIREBASE_SERVICE_ACCOUNT`, OAuth 2.0, la lecture Firestore `config/users`, la répartition des tokens, puis teste avec `validate_only=true` la validation FCM via Google Auth et le JWT WebCrypto identique à celui de la route d'administration. Lecture seule : aucune notification livrée, aucune donnée modifiée. | Push sur ce fichier ; manuel |

## Scripts
- `scripts/play_tracks.py` : liste, promotion, pourcentage et arrêt sur les pistes Google Play.
- `scripts/library_md.py` : génération de `PLAY_LIBRARY.md`.
- `store/build_store_assets.py` : composition des visuels de la fiche.

## Caches de dépendances
- Gradle utilise `gradle/actions/setup-gradle@v4` pour les builds Android.
- Les paquets Flutter sont mis en cache dans Pub, avec une clé dérivée de `pubspec.lock` et de Flutter 3.50.1.
- npm conserve les téléchargements Firebase Admin, Wrangler et de la police des captures.
- pip conserve les téléchargements des outils Google Play et des dépendances Python des visuels.
- Les caches ne contiennent ni secrets, ni clés de signature, ni livrables générés. Les installations restent exécutées à chaque workflow ; le cache accélère leur résolution sans remplacer la validation des dépendances.
- Le SDK Flutter, Chromium et ses dépendances système, ainsi que l'installation Ruby de Fastlane dans le workflow des captures, ne sont pas mis en cache : ils ne disposent pas ici de clés de verrouillage fiables, et la configuration de cache Flutter précédente avait rendu la commande `flutter` indisponible.

## Version
`versionCode` = `10084 + numéro de run`. Le nom de version vient de Firestore (`scripts/get_version.js`, dans le dépôt H_BIBLE).

## Secrets (noms seulement)
`GH_PRIVATE_TOKEN`, `ANDROID_KEYSTORE_BASE64`, `ANDROID_STORE_PASSWORD`, `ANDROID_KEY_PASSWORD`, `ANDROID_KEY_ALIAS`, `FIREBASE_SERVICE_ACCOUNT`, `PLAY_STORE_JSON`, `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`.

## Voir aussi
Documentation de l'app : dépôt `H_BIBLE`, `docs/RELEASE.md`.


## Séparation des responsabilités

- **Ce dépôt** : les sept workflows permanents [01] à [07] de compilation, déploiement, synchronisation de livraison, gestion Play Store et captures de la fiche, plus le diagnostic ponctuel [08] demandé.
- **[H-BIBLE-OPERATIONS](https://github.com/H-DEV-243/H-BIBLE-OPERATIONS)** : maintenance, nettoyage, inventaires, découpage, réparations, vérifications et migrations ponctuelles.

Les workflows de ce dépôt ne doivent pas être utilisés comme emplacement pour des opérations ponctuelles sans rapport avec les builds/publications, sauf demande explicite de Hans.
