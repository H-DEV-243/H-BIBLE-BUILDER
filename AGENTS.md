# AGENTS.md — H-BIBLE-BUILDER

> **Lis ce fichier en entier avant toute modification.** Langue : **français** partout.

Ce dépôt ne contient **pas** l'application : il contient les **workflows GitHub Actions** qui compilent H-BIBLE (code dans `H-DEV-243/H_BIBLE`) et la publient sur Google Play (`com.h.h_bible`). Une erreur ici peut casser un build ou publier en production : prudence.

## 1. Ordre de lecture (≈ 1 500 tokens)
1. Les **5 premières entrées** de `docs/ai/AI_CHANGELOG.md` (la plus récente est en haut)
2. `docs/WORKFLOWS.md` (rôle de chaque workflow)
3. Le workflow concerné par la tâche, et lui seul

Pour l'état du produit, les règles du code et la carte de l'app : voir `AGENTS.md` et `docs/ai/` du dépôt **H_BIBLE**.

## 2. Journal obligatoire (règle n°1)
Après **chaque** modification de ce dépôt, **avant de rendre la main** :
1. Heure **réelle** : `TZ=Africa/Kinshasa date '+%Y-%m-%d %H:%M'` (ou l'outil d'heure de ta plateforme, ou l'heure donnée par Hans). Pas d'horloge : écris `⚠ heure non vérifiée`, n'invente jamais une heure.
2. Ajoute une entrée **tout en haut** de `docs/ai/AI_CHANGELOG.md`, sous la ligne `<!-- NOUVELLES ENTRÉES CI-DESSOUS -->`, avec le modèle du fichier (date, heure, IA, fait, pourquoi, fichiers, vérifié).
3. Mets à jour `docs/WORKFLOWS.md` si tu ajoutes, retires ou changes le rôle d'un workflow.
4. Le log est dans le **même commit** que la modification.

Une entrée par tâche · n'efface jamais les entrées des autres · jamais de secret dans un log · lecture seule = pas d'entrée. **Modification sans log = travail incomplet.**
Si la modification concerne aussi le code de l'app, écris aussi une entrée dans le journal du dépôt `H_BIBLE`.

## 3. Règles de sécurité (strictes)
- **Jamais** de valeur de secret dans un fichier, un commit ou un log. On cite les noms : `GH_PRIVATE_TOKEN`, `ANDROID_KEYSTORE_BASE64`, `ANDROID_STORE_PASSWORD`, `ANDROID_KEY_PASSWORD`, `ANDROID_KEY_ALIAS`, `FIREBASE_SERVICE_ACCOUNT`, `PLAY_STORE_JSON`.
- **Ne jamais déclencher ni modifier la mise en production** (`release_playstore.yml`) sans ordre explicite de Hans. La confirmation `PUBLIER` doit rester obligatoire.
- Ne change pas la formule du `versionCode` (`10084 + numéro de run`) ni la lecture de version Firestore sans demande : un `versionCode` plus bas que celui de Google Play est refusé.
- Garde Java 21 (exigé par le lint d'AGP 9) et Flutter `3.50.1` tant que Hans n'a pas demandé de changer.
- Un push qui touche `android/**`, `lib/**`, `pubspec.yaml`, `trigger_build.txt` ou `release_android_aab.yml` **déclenche un build** : ne les modifie pas à la légère.

## 4. Économie de tokens
- Lis les logs de CI par la fin (`tail -n 80`), jamais en entier.
- Un workflow = un fichier : n'ouvre que celui qui est concerné.
- Patch ciblé, pas de réécriture complète d'un workflow.
- Réponse courte : résultat d'abord.

## 5. Avant de rendre la main
- [ ] YAML valide (indentation, noms de secrets exacts)
- [ ] Aucune publication en production déclenchée
- [ ] Entrée ajoutée dans `docs/ai/AI_CHANGELOG.md` (date + heure exactes)
- [ ] `docs/WORKFLOWS.md` à jour si nécessaire
