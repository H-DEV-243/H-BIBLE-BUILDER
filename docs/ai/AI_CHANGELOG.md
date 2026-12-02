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

### 2026-12-02 20:53 WAT — Claude (claude.ai · Sonnet 5.5) — docs
- **Demande de Hans** : mettre en place la documentation et les journaux d'agents IA dans les dépôts, pour économiser les tokens.
- **Fait** : création de `AGENTS.md` (+ `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md`), de ce journal, de `docs/WORKFLOWS.md` ; réécriture du `README.md` (c'était une copie de celui d'un site Next.js, sans rapport avec ce dépôt).
- **Pourquoi** : aucune consigne pour les IA ici, alors que ce dépôt peut publier en production.
- **Fichiers** : `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, `.github/copilot-instructions.md`, `docs/ai/AI_CHANGELOG.md`, `docs/WORKFLOWS.md`.
- **Vérifié** : lecture de `release_playstore.yml`, `release_android_aab.yml` et `PLAY_LIBRARY.md`. Aucun workflow modifié ; les fichiers ajoutés ne correspondent à aucun filtre de déclenchement de build.
- **À savoir / suite** : `release_android.yml`, `library_playstore.yml`, `deploy_web.yml`, `auto_sync_firestore.yml` et `scripts/` n'ont pas été lus en détail ; leur rôle dans `docs/WORKFLOWS.md` est à confirmer.
