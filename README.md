# Chaîne CI/CD sécurisée (DevSecOps)

Projet de 5e année – EMSI. Mise en place d'une chaîne CI/CD qui intègre la sécurité à chaque étape (*shift left*), bloque automatiquement les livraisons non conformes et se protège elle-même.

## Architecture du pipeline

```mermaid
flowchart LR
  A[Push / Pull Request] --> B[Secrets<br/>Gitleaks]
  A --> C[SAST<br/>Bandit + Semgrep]
  A --> D[SCA<br/>Trivy]
  B --> E[Build + Tests<br/>flake8 + pytest]
  C --> E
  D --> E
  E --> F[Conteneur<br/>Hadolint + Trivy image]
  F --> G[Publication GHCR<br/>SBOM Syft + signature Cosign]
  G --> H[Vérification signature<br/>+ déploiement staging]
  H --> I[DAST<br/>OWASP ZAP]
```

Les jobs 1 à 3 tournent en parallèle. Chaque job dépend du précédent : si un contrôle échoue, la suite est bloquée (*quality gate*).

## Stack technique

| Domaine | Outils |
|---|---|
| Application | Python 3.11, Flask, SQLite, gunicorn |
| CI/CD | GitHub Actions |
| Conteneur | Docker (image `python:3.11-slim` verrouillée par sha256, utilisateur non-root) |
| Secrets | Gitleaks |
| SAST | Bandit, Semgrep |
| SCA | Trivy (filesystem) |
| Conteneur | Hadolint, Trivy (image) |
| Supply chain | Syft (SBOM CycloneDX), Cosign (signature keyless OIDC), GHCR |
| DAST | OWASP ZAP (baseline) |
| Gouvernance | Protection de branche, Dependabot, CODEOWNERS, OpenSSF Scorecard |

## Structure du dépôt

```
app/                     Application Flask + Dockerfile + tests
infra/docker-compose.yml Déploiement de l'environnement de staging
policies/zap-rules.tsv   Exceptions DAST justifiées
docs/                    Documentation (politique de sécurité du pipeline)
.github/workflows/       ci.yml (pipeline DevSecOps), scorecard.yml
.github/dependabot.yml   Mises à jour automatiques des dépendances
.github/CODEOWNERS       Responsable du code
SECURITY.md              Signalement des vulnérabilités
```

## Lancer l'application en local

```bash
cd app
docker build -t notes-app .
docker run -p 5000:5000 notes-app
```

Application disponible sur http://localhost:5000 (route de santé : `/health`).

## Contribuer (guide développeur)

La branche `main` est protégée : aucun push direct n'est accepté.

1. Créer une branche : `git checkout -b ma-modification`
2. Commiter puis pousser : `git push -u origin ma-modification`
3. Ouvrir une Pull Request vers `main`
4. Attendre que les 5 contrôles obligatoires soient verts : Secrets, SAST, SCA, Build + Tests, Sécurité du conteneur
5. Fusionner la Pull Request

Si un contrôle échoue, ouvrir le job dans l'onglet **Actions**, corriger le problème signalé et pousser à nouveau sur la même branche.

## Politique de sécurité

Seuils bloquants, exceptions et gestion des faux positifs : voir [docs/politique-securite.md](docs/politique-securite.md).
Signalement d'une vulnérabilité : voir [SECURITY.md](SECURITY.md).

## Résultats

| Contrôle | Avant | Après |
|---|---|---|
| Failles dans le code (SAST) | 3 | 0 |
| Dépendances vulnérables HIGH (SCA) | 3 | 0 |
| Remarques Dockerfile (Hadolint) | 2 | 0 |
| Failles HIGH dans l'image (Trivy) | 4 | 0 |
| Avertissements DAST (ZAP) | 7 | 0 |
| Note OpenSSF Scorecard | 4.3 / 10 | 5.6 / 10 |

## Licence

MIT – voir [LICENSE](LICENSE).
