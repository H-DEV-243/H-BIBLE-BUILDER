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

### 2026-12-27 13:53 WAT — GPT-6 — fix
- **Demande de Hans** : vérifier depuis H-BIBLE-BUILDER la configuration Firebase et les autorisations nécessaires à l'envoi FCM HTTP v1.
- **Fait** : ajout du workflow ponctuel `diagnose_fcm_http_v1.yml`. Il valide le JSON du secret `FIREBASE_SERVICE_ACCOUNT`, obtient un jeton OAuth 2.0, lit les documents `config/users`, classe les tokens par plateforme et teste FCM avec `validate_only=true`. Une seconde étape reproduit exactement la signature JWT WebCrypto de la route d'administration avant de valider un token Android. Mise à jour du catalogue des workflows.
- **Pourquoi** : isoler les problèmes de compte de service, OAuth, accès Firestore, API FCM, permission IAM `cloudmessaging.messages.create` et tokens Android sans livrer de notification.
- **Fichiers** : `.github/workflows/diagnose_fcm_http_v1.yml`, `docs/WORKFLOWS.md`, `docs/ai/AI_CHANGELOG.md`.
- **Vérifié** : deux exécutions GitHub Actions réussies. OAuth Google Auth et JWT WebCrypto exact de la route acceptés ; lecture Firestore réussie ; validation FCM HTTP v1 HTTP 200 avec les deux mécanismes sur un token Android. Un autre token testé retourne `UNREGISTERED`. Aucune notification livrée, aucune donnée Firestore modifiée, aucun build Android, déploiement ou publication Play Store déclenché.
- **À savoir / suite** : la requête FCM utilise `validate_only=true` et ne livre aucun message. Les tokens et clés privées ne sont jamais écrits dans les logs.
