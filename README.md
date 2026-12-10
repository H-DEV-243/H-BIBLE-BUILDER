# H-BIBLE-BUILDER

Dépôt des **workflows GitHub Actions** qui compilent et publient l'application [H-BIBLE](https://github.com/H-DEV-243/H_BIBLE) sur Google Play (`com.h.h_bible`).

## Règle pour les IA : workflows temporaires

**Ne crée pas un workflow permanent pour une intervention ponctuelle.** Si une IA doit exécuter une opération qui n'est couverte par aucun des workflows permanents, elle crée un workflow temporaire, l'exécute, puis le supprime.

### Procédure obligatoire

1. Lire [AGENTS.md](AGENTS.md), les cinq dernières entrées de [AI_CHANGELOG.md](docs/ai/AI_CHANGELOG.md) et [WORKFLOWS.md](docs/WORKFLOWS.md).
2. Vérifier l'état réel du dépôt et confirmer qu'aucun workflow permanent ne couvre déjà l'opération.
3. Créer une branche dédiée et unique : `ia/<sujet-court>`.
4. Créer un seul fichier temporaire : `.github/workflows/ia-<sujet-court>.yml`. Ne pas toucher aux six workflows permanents numérotés [01] à [06].
5. Déclencher le workflow par un événement `push` limité à sa branche dédiée. Le fichier étant sur une branche de travail, ne pas compter sur `workflow_dispatch` : le lancement manuel exige que le workflow soit présent sur la branche par défaut.
6. Limiter les permissions au strict nécessaire. Pour l'auto-suppression, utiliser uniquement `contents: write` sur le job qui en a besoin. Ne jamais afficher, écrire dans les logs ou incorporer de secret dans le fichier.
7. Exécuter l'opération demandée, contrôler son résultat et conserver les logs du run.
8. **Dernière étape du workflow : supprimer son propre fichier**, même si l'opération échoue, avec `if: always()`. Faire cette suppression par un commit sur la branche temporaire avec le `GITHUB_TOKEN`. Ne jamais supprimer ou modifier un workflow permanent.
9. Vérifier sur GitHub que le commit de suppression existe. Si l'auto-suppression échoue, l'IA supprime elle-même le fichier temporaire après avoir examiné les logs.
10. Après vérification, supprimer la branche temporaire si elle n'est plus utile. Mettre à jour le changelog selon les règles d'AGENTS.md.

### Exemple d'auto-suppression

À placer **en dernière étape** du job. Le job doit déclarer `permissions: contents: write` et le checkout doit conserver les identifiants Git (`persist-credentials: true`, valeur par défaut de `actions/checkout`).

```yaml
      - name: Supprimer ce workflow temporaire
        if: always()
        env:
          GH_TOKEN: ${{ github.token }}
          WORKFLOW_FILE: .github/workflows/ia-SUJET.yml
          BRANCH_NAME: ${{ github.ref_name }}
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          if [ -f "$WORKFLOW_FILE" ]; then
            git rm "$WORKFLOW_FILE"
            git commit -m "chore: supprimer le workflow temporaire"
            git push origin "HEAD:$BRANCH_NAME"
          else
            echo "Le workflow temporaire est déjà absent."
          fi
```

Le `GITHUB_TOKEN` fourni par GitHub est utilisé par le checkout pour pousser le commit. La variable `GH_TOKEN` ci-dessus n'est pas nécessaire à Git lui-même ; ne l'ajouter que si une commande GitHub CLI en a besoin. Le push de nettoyage effectué avec `GITHUB_TOKEN` ne déclenche normalement pas un nouveau workflow `push`, ce qui évite une boucle.

### Interdictions et garde-fous

- Ne jamais pousser un workflow temporaire directement sur `main) uniquement pour le rendre lançable.
- Ne jamais fusionner un workflow temporaire dans `main`.
- Ne jamais supprimer les workflows permanents [01] à [06], ni modifier leurs déclencheurs pour contourner cette règle.
- Ne jamais lancer une publication ou une promotion Play Store en production sans demande explicite de Hans et sans conserver la confirmation `PUBLIER`.
- Ne pas utiliser `pull_request_target`, ne pas exécuter du code non fiable avec des secrets et ne pas donner des permissions globales inutiles.
- Une opération qui doit être conservée et réutilisée régulièrement doit faire l'objet d'une demande explicite avant de devenir un workflow permanent.

**Principe : un besoin ponctuel = une branche + un workflow temporaire + un run vérifié + suppression du fichier.** Aucun workflow temporaire ne doit rester après l'intervention.

## Workflows permanents

- Compilation de l'AAB et envoi sur la piste interne.
- Promotion vers la production (confirmation obligatoire), pourcentage de déploiement et arrêt.
- Liste des versions Google Play : [`PLAY_LIBRARY.md`](PLAY_LIBRARY.md).

## Documentation

- [Rôle des workflows permanents](docs/WORKFLOWS.md)
- **Pour les IA** : [`AGENTS.md`](AGENTS.md) (journal obligatoire dans [`docs/ai/AI_CHANGELOG.md`](docs/ai/AI_CHANGELOG.md)).
- Documentation de l'application : dépôt [`H_BIBLE`](https://github.com/H-DEV-243/H_BIBLE), dossier `docs/`.

## Sécurité

Aucun secret dans ce dépôt : tout est dans les paramètres GitHub Actions (noms listés dans [`docs/WORKFLOWS.md`](docs/WORKFLOWS.md)).

---
© 2024–2026 H. Tous droits réservés.
