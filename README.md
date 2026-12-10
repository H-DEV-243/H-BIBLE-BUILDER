# H-BIBLE-BUILDER

Dépôt exclusivement consacré aux **workflows de compilation et de publication** de l'application [H-BIBLE](https://github.com/H-DEV-243/H_BIBLE) sur Google Play (`com.h.h_bible`).

## Workflows permanents

- [01] FIREBASE — Synchronisation Firestore
- [02] WEB — Compilation et déploiement
- [03] ANDROID — Build APK
- [04] ANDROID — Build AAB / Piste interne
- [05] PLAY STORE — Bibliothèque des versions
- [06] PLAY STORE — Promotion et production

Les opérations ponctuelles de maintenance, nettoyage, inventaire, découpage, réparation et migration sont désormais séparées dans le dépôt **[H-BIBLE-OPERATIONS](https://github.com/H-DEV-243/H-BIBLE-OPERATIONS)**.

## Documentation
- [Workflows de build/publication](docs/WORKFLOWS.md)
- **Pour les IA** : [`AGENTS.md`](AGENTS.md) (journal obligatoire dans [`docs/ai/AI_CHANGELOG.md`](docs/ai/AI_CHANGELOG.md))
- Opérations et maintenance : [H-BIBLE-OPERATIONS](https://github.com/H-DEV-243/H-BIBLE-OPERATIONS)
- Documentation de l'application : dépôt [`H_BIBLE`](https://github.com/H-DEV-243/H_BIBLE), dossier `docs/`

## Sécurité
Les secrets de build/publication restent dans les paramètres GitHub Actions de ce dépôt (noms listés dans [`docs/WORKFLOWS.md`](docs/WORKFLOWS.md)). Les opérations de maintenance utilisent le dépôt séparé et son propre secret `GH_PRIVATE_TOKEN`.

---
© 2024–2026 H. Tous droits réservés.
