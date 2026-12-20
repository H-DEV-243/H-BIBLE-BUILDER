# Journal des agents IA — H-BIBLE-BUILDER

> Une entrée par tâche, **la plus récente en haut**. Date et heure **réelles** (Kinshasa, WAT = UTC+1).
> Ne modifie jamais les entrées des autres. Rotation : au-delà de 40 entrées, déplace les plus anciennes dans `docs/ai/archive/AAAA-MM.md`.
> Règles complètes : `AGENTS.md` §2.

## Modèle à copier

```markdown
### AAAA-MM-JJ HH:MM WAT — <IA et modèle> — <type : build | fix | docs | chore>
- **Demande de Hans** : <en une phrase>
- **Fait** : <ce qui a changé, concrètement>
- **Pourquoi** : <raison / cause trouvée>
- **Fichiers** : <liste>
- **Vérifié** : <YAML valide, run de test, ou « rien lancé »>
- **À savoir / suite** : <pièges, reste à faire, ou « rien »>
```

<!-- NOUVELLES ENTRÉES CI-DESSOUS -->

### 2026-12-20 20:43 WAT — GitHub Copilot — build
- **Demande de Hans** : optimiser les téléchargements en cache dans les workflows du dépôt.
- **Fait** : ajout de caches Pub (clés liées à `pubspec.lock` et Flutter 3.50.1), npm, pip et Gradle selon les outils utilisés ; retrait des installations `pip install sqlite3`, inutile car `sqlite3` fait partie de Python. Documentation des caches mise à jour.
- **Pourquoi** : réutiliser les dépendances téléchargées entre les exécutions, limiter les appels réseau et éviter de télécharger un paquet Python qui n'est pas nécessaire.
- **Fichiers** : `.github/workflows/auto_sync_firestore.yml`, `.github/workflows/deploy_web.yml`, `.github/workflows/library_playstore.yml`, `.github/workflows/release_android.yml`, `.github/workflows/release_android_aab.yml`, `.github/workflows/release_playstore.yml`, `.github/workflows/store_listing.yml`, `docs/WORKFLOWS.md`, `docs/ai/AI_CHANGELOG.md`.
- **Vérifié** : tous les workflows parsés par Ruby YAML ; les blocs shell de toutes les étapes `run` validés par `bash -n` ; `git diff --check` réussi. Aucun workflow lancé.
- **À savoir / suite** : les caches ne contiennent ni secrets ni livrables. Le SDK Flutter, Chromium/dépendances système et l'installation Fastlane des captures restent téléchargés/installés à chaque run (absence de clés stables, et cache Flutter ayant déjà cassé la commande). La fusion déclenchera les workflows Android et Web qui surveillent leurs propres fichiers ; cela peut lancer un build interne, un APK et un déploiement Web Cloudflare. Les publications Google Play restent manuelles et la confirmation `PUBLIER` est inchangée.

### 2026-12-20 20:37 WAT — GitHub Copilot — fix
- **Demande de Hans** : corriger le workflow Android AAB après son échec sur une limitation de débit Maven Central (HTTP 429).
- **Fait** : activation du cache Gradle avec `gradle/actions/setup-gradle@v4` ; ajout de quatre tentatives du build AAB avec attentes progressives de 30, 60 puis 120 secondes, uniquement si les logs indiquent HTTP 429.
- **Pourquoi** : réduire les téléchargements répétés et absorber les limitations temporaires de Maven Central sans répéter les erreurs de compilation ordinaires.
- **Fichiers** : `.github/workflows/release_android_aab.yml`, `docs/ai/AI_CHANGELOG.md`.
- **Vérifié** : `git diff --check` réussi ; aucun build Android ou lancement GitHub Actions effectué.
- **À savoir / suite** : le workflow ne publie que sur la piste interne ; une modification de ce fichier sur `main` déclenche le build AAB.

### 2026-12-15 07:41 WAT — Claude (claude.ai · Sonnet 5.5) — build
- **Demande de Hans** : créer les visuels de la fiche Google Play (captures avec textes et mock-ups, dans le thème clair) et un workflow qui remplace les captures actuelles sur Google Play et se met à jour automatiquement quand une capture change.
- **Fait** : ajout du dossier `store/` (générateur Python + Chromium `build_store_assets.py`, textes et ordre dans `screenshots.json`, logo recadré, README) et du workflow `[07] STORE — Captures Google Play` (`store_listing.yml`). Il compose 8 captures 1080×1920 et l'image de présentation 1024×500 (police Bricolage Grotesque via npm 5.3.2), les sauvegarde en artefact, puis lance `fastlane run supply` limité aux images et captures avec `sync_image_upload` (remplace celles de la fiche). Déclenché par un push sur `store/captures/*.png`, `store/screenshots.json`, le générateur ou `store/assets/**` ; manuel avec choix d'envoi oui/non (non par défaut). Mise à jour de `docs/WORKFLOWS.md`.
- **Pourquoi** : Hans veut une fiche soignée, reproductible, où changer une capture suffit à mettre à jour la fiche. Les textes de la fiche ne sont jamais envoyés (`skip_upload_metadata`).
- **Fichiers** : `store/screenshots.json`, `store/build_store_assets.py`, `store/assets/logo_crop.svg`, `store/.gitignore`, `store/README.md`, `store/captures/LISEZMOI.txt`, `.github/workflows/store_listing.yml`, `docs/WORKFLOWS.md`, `docs/ai/AI_CHANGELOG.md`.
- **Vérifié** : générateur exécuté dans un environnement de test avec les 8 captures de Hans : 8 visuels + image de présentation, identiques pixel pour pixel aux visuels validés par Hans. YAML relu à la main. Workflow jamais exécuté sur GitHub ; `fastlane supply` jamais exécuté (comportement exact de `sync_image_upload` et droits du compte de service `PLAY_STORE_JSON` non vérifiés).
- **À savoir / suite** : les captures brutes (PNG) ne peuvent pas être poussées par cet outil : Hans doit les déposer dans `store/captures/` (fournies dans le zip, déjà nommées). Tant qu'elles manquent, le workflow ne fait rien (avertissement). Dès qu'elles arrivent sur `main`, il modifie la **fiche publique** : vérifier avant dans la Play Console la langue par défaut (`locale` = `fr-FR` dans `screenshots.json`) et que le compte de service peut gérer la fiche. Pour une première vérification sans toucher à la fiche : lancer le workflow à la main avec envoi = non et lire l'artefact.

### 2026-12-14 08:06 WAT — Claude (claude.ai · Sonnet 5.5) — build
- **Demande de Hans** : migrer le déploiement Web de Firebase Hosting (quota de bande passante mensuel dépassé, site hbible.app en erreur) vers Cloudflare ; les secrets `CLOUDFLARE_API_TOKEN` et `CLOUDFLARE_ACCOUNT_ID` ont été ajoutés par Hans.
- **Fait** : dans `deploy_web.yml`, remplacement de l'étape Firebase Hosting par : création de `build/web/_redirects` (`/termes`, `/confidentialite`, `/d/*`, équivalents des rewrites de `firebase.json`) et `build/web/_headers` (Content-Type de `assetlinks.json`), contrôle des limites Cloudflare Pages (25 Mio/fichier, 20 000 fichiers), puis `wrangler pages deploy build/web` vers le projet `hbible` (créé s'il n'existe pas). Mise à jour de `docs/WORKFLOWS.md` (rôle de [02], noms des deux secrets).
- **Pourquoi** : Firebase Hosting (plan gratuit) coupe le site au-delà de 10 Go/mois ; Cloudflare Pages sert les fichiers statiques sans facturer la bande passante. Les rewrites sont recréés dans le workflow pour ne pas toucher au dépôt H_BIBLE (un push sur `lib/**` déclencherait des builds).
- **Fichiers** : `.github/workflows/deploy_web.yml`, `docs/WORKFLOWS.md`, `docs/ai/AI_CHANGELOG.md`.
- **Vérifié** : lecture de `AGENTS.md`, `docs/WORKFLOWS.md`, `deploy_web.yml`, `firebase.json` (H_BIBLE). YAML relu à la main ; aucun run lancé, aucun secret lu ni écrit.
- **À savoir / suite** : à la fusion, `deploy_web.yml` se déclenche sur `main` (déploiement Web uniquement, ni APK, ni AAB, ni Play Store). Le site sera d'abord sur `hbible.pages.dev` ; le domaine `hbible.app` reste sur Firebase tant que Hans n'a pas rattaché le domaine au projet Pages (DNS). Le jeton Cloudflare doit avoir la permission « Cloudflare Pages : Modifier ». Règles `_redirects` (réécritures 200 vers `/terms`, `/privacy`, `/defi`) à tester sur l'URL pages.dev. Firebase Hosting n'est plus déployé ; Firestore, Messaging et Analytics ne changent pas.

### 2026-12-13 ⚠ heure non vérifiée GMT — GPT-6 — fix
- **Demande de Hans** : annuler les commits ajoutant les caches et les nouvelles tentatives au build Android après l'échec du workflow.
- **Fait** : restauration de la configuration Flutter et de la commande Build AAB antérieures ; retrait des ajouts de cache Gradle/Flutter/npm et de la boucle de nouvelles tentatives. L'entrée initiale est conservée pour l'historique.
- **Pourquoi** : la configuration du cache Flutter a provoqué `flutter: command not found` dans le build suivant.
- **Fichiers** : `.github/workflows/release_android_aab.yml`, `docs/ai/AI_CHANGELOG.md`.
- **Vérifié** : contrôle textuel du retour arrière ; validation YAML et build non lancés.
- **À savoir / suite** : retour arrière soumis dans une PR ; il faudra fusionner cette PR pour restaurer `main`.

### 2026-12-13 18:26 GMT — GPT-6 — build
- **Demande de Hans** : ajouter la mise en cache des dépendances utilisées par le build Android et une reprise progressive en cas de HTTP 429.
- **Fait** : activation du cache Gradle (dépendances et wrapper), du cache Pub/Flutter et du cache de téléchargement npm ; ajout de 4 tentatives maximum pour le build AAB, avec attentes de 15, 30 puis 60 secondes uniquement lorsque les logs signalent HTTP 429.
- **Pourquoi** : réutiliser les dépendances entre les exécutions et absorber les limitations temporaires de Maven Central sans relancer les erreurs de compilation ordinaires.
- **Fichiers** : `.github/workflows/release_android_aab.yml`, `docs/ai/AI_CHANGELOG.md`.
- **Vérifié** : contrôle textuel du patch ; validation YAML et exécution du workflow non lancées.
- **À savoir / suite** : les caches Actions restent soumis à l'expiration GitHub après 7 jours sans accès et à l'éviction liée au stockage ; aucune étape de publication ni aucun secret n'a été modifié.

### 2026-12-10 ⚠ heure non vérifiée GMT — GPT-6 — docs
- **Demande de Hans** : séparer les workflows d'opérations des workflows de compilation et de publication dans un dépôt dédié.
- **Fait** : préparation de la mise à jour du README et du catalogue pour réserver H-BIBLE-BUILDER aux six workflows permanents ; lien vers H-BIBLE-OPERATIONS ajouté.
- **Pourquoi** : éviter de mélanger maintenance ponctuelle et chaîne de build/publication.
- **Fichiers** : `README.md`, `docs/WORKFLOWS.md`, `docs/ai/AI_CHANGELOG.md`.
- **Vérifié** : documentation source et règles AGENTS.md relues ; changements préparés sur une branche dédiée.
- **À savoir / suite** : PR à examiner avant fusion. Le dépôt H-BIBLE-OPERATIONS a été constaté public ; le rendre privé avant d'y transférer des automatisations utilisant `GH_PRIVATE_TOKEN`.


### 2026-12-10 16:16 GMT — GPT-6 — fix
- **Demande de Hans** : corriger l'affichage des workflows et rétablir leur lancement manuel dans GitHub Actions.
- **Fait** : mise entre guillemets YAML des six valeurs `name:` préfixées par [01] à [06].
- **Pourquoi** : les crochets non cités rendaient les déclarations YAML invalides ; les exécutions déclenchées par la fusion échouaient avant le démarrage des jobs et GitHub affichait le chemin du fichier au lieu du nom.
- **Fichiers** : les six fichiers de `.github/workflows/`, `docs/ai/AI_CHANGELOG.md`.
- **Vérifié** : correction textuelle préparée ; validation YAML et exécution GitHub à effectuer après fusion.
- **À savoir / suite** : aucun déclencheur, job, secret ou paramètre de publication modifié. Aucun lancement de promotion Play Store.

### 2026-12-10 16:07 GMT — GPT-6 — chore
- **Demande de Hans** : préfixer les six workflows GitHub Actions par un numéro pour les rendre faciles à repérer et à ordonner.
- **Fait** : ajout des préfixes [01] à [06] dans les noms affichés des workflows ; mise à jour du tableau documentaire. Aucun déclencheur, job, secret ou paramètre de publication modifié.
- **Pourquoi** : faciliter le repérage des workflows dans l'onglet Actions.
- **Fichiers** : les six fichiers de `.github/workflows/`, `docs/WORKFLOWS.md`, `docs/ai/AI_CHANGELOG.md`.
- **Vérifié** : comparaison textuelle ciblée ; aucune exécution de workflow ni validation YAML automatisée lancée.
- **À savoir / suite** : changements préparés sur une branche dédiée et soumis en PR ; ne pas fusionner sans accepter les déclenchements existants sur `main` (déploiement Web, APK et AAB interne).


### 2026-12-10 09:45 WAT — Claude (claude.ai · Sonnet 5.5) — build
- **Demande de Hans** : lancer le build Android (piste interne Play) après la migration `material_ui` / `cupertino_ui`, la lecture des `.bin` sur le Web et le passage de `flutter analyze` à 0.
- **Fait** : ajout d'un commentaire dans `release_android_aab.yml` (avant l'étape « Build AAB ») pour déclencher le workflow, qui surveille son propre fichier. Aucun autre changement.
- **Pourquoi** : pas de déclenchement manuel disponible depuis cet outil ; modifier ce fichier ne déclenche que ce workflow (`deploy_web.yml` et `release_android.yml` ne surveillent pas ce fichier), donc ni publication Web ni APK GitHub.
- **Fichiers** : `.github/workflows/release_android_aab.yml`, `docs/ai/AI_CHANGELOG.md`.
- **Vérifié** : lecture des trois workflows concernés et de leurs filtres `paths`. Résultat du build à lire dans l'onglet Actions : non connu au moment de l'écriture.
- **À savoir / suite** : le build part sur la piste **interne** uniquement ; aucune promotion en production (elle exige la confirmation « PUBLIER » dans `release_playstore.yml`). À tester sur téléphone : démarrage de l'app (réglage R8 d'AGP 9, ADR-0001) et apparence après la migration Material.

### 2026-12-07 05:23 WAT — Claude (claude.ai · Sonnet 5.5) — build
- **Demande de Hans** : analyser les règles ProGuard/R8 et les amener « à 100 % » sans casser l'app ; Hans a accepté d'ajouter la sauvegarde des rapports.
- **Fait** : ajout, dans `release_android_aab.yml`, d'une étape `upload-artifact` (après « Build AAB », avant Fastlane, `if: always()`) qui sauvegarde `build/app/outputs/mapping/release/` (mapping.txt, missing_rules.txt…) et `build/native-debug-symbols/` (symboles Dart de `--split-debug-info`), 90 jours.
- **Pourquoi** : impossible de mesurer l'obscurcissement ni de lire les crashs Dart sans ces fichiers ; durcir `proguard-rules.pro` à l'aveugle risque de refaire planter l'app au démarrage (voir ADR-0001 de H_BIBLE). Aucune règle ProGuard modifiée.
- **Fichiers** : `.github/workflows/release_android_aab.yml`, `docs/ai/AI_CHANGELOG.md`.
- **Vérifié** : lecture de `release_android_aab.yml`, `proguard-rules.pro`, `build.gradle.kts`, `AndroidManifest.xml`, `gradle.properties`, des 3 classes Kotlin. YAML relu ; aucun run lancé par moi. Le push sur ce workflow déclenche un build (piste interne uniquement, pas de production).
- **À savoir / suite** : après le build, télécharger l'artefact `rapports-r8-et-symboles-<n°>` (onglet Actions) et lire `missing_rules.txt` ; durcir ensuite seulement les règles prouvées inutiles, avec test sur téléphone. Les symboles Dart sont à conserver pour chaque version publiée.

### 2026-12-02 20:53 WAT — Claude (claude.ai · Sonnet 5.5) — docs
- **Demande de Hans** : mettre en place la documentation et les journaux d'agents IA dans les dépôts, pour économiser les tokens.
- **Fait** : création de `AGENTS.md` (+ `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md`), de ce journal, de `docs/WORKFLOWS.md` ; réécriture du `README.md` (c'était une copie de celui d'un site Next.js, sans rapport avec ce dépôt).
- **Pourquoi** : aucune consigne pour les IA ici, alors que ce dépôt peut publier en production.
- **Fichiers** : `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, `.github/copilot-instructions.md`, `docs/ai/AI_CHANGELOG.md`, `docs/WORKFLOWS.md`.
- **Vérifié** : lecture de `release_playstore.yml`, `release_android_aab.yml` et `PLAY_LIBRARY.md`. Aucun workflow modifié ; les fichiers ajoutés ne correspondent à aucun filtre de déclenchement de build.
- **À savoir / suite** : `release_android.yml`, `library_playstore.yml`, `deploy_web.yml`, `auto_sync_firestore.yml` et `scripts/` n'ont pas été lus en détail ; leur rôle dans `docs/WORKFLOWS.md` est à confirmer.
