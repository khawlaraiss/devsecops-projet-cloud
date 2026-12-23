# Politique de sécurité du pipeline CI/CD

## 1. Objectif
Définir les règles appliquées automatiquement par la chaîne CI/CD : ce qui bloque une livraison, comment sont traitées les exceptions et les faux positifs, et dans quels délais les vulnérabilités doivent être corrigées.

## 2. Seuils bloquants

| Contrôle | Outil | Bloque si |
|---|---|---|
| Secrets | Gitleaks | Au moins 1 secret détecté (tout niveau) |
| SAST | Bandit | Au moins 1 problème de sévérité MEDIUM ou HIGH (`-ll`) |
| SAST | Semgrep | Au moins 1 finding bloquant (`--error`) |
| SCA | Trivy fs | Au moins 1 CVE HIGH ou CRITICAL |
| Qualité | flake8 + pytest | Erreur de style ou test en échec |
| Dockerfile | Hadolint | Au moins 1 règle non respectée |
| Image | Trivy image | Au moins 1 CVE HIGH ou CRITICAL corrigeable (`--ignore-unfixed`) |
| Signature | Cosign verify | Image non signée par le pipeline du dépôt |
| DAST | OWASP ZAP | Au moins 1 alerte WARN ou FAIL non couverte par une exception |

Les vulnérabilités MEDIUM et LOW ne bloquent pas la livraison. Elles sont suivies via Dependabot et OpenSSF Scorecard.

## 3. Délais de correction

| Sévérité | Délai maximal |
|---|---|
| CRITICAL | 24 heures |
| HIGH | 7 jours |
| MEDIUM | 30 jours |
| LOW | Prochaine mise à jour planifiée |

## 4. Exceptions et faux positifs

Une exception n'est acceptée que si :
1. elle est justifiée par écrit (pourquoi ce n'est pas un risque réel) ;
2. elle est enregistrée dans un fichier versionné du dépôt ;
3. elle passe par une Pull Request validée par le responsable (CODEOWNERS) ;
4. elle est revue à chaque modification majeure de l'application.

Il est interdit de désactiver un contrôle ou d'abaisser un seuil pour faire passer une livraison.

### Exceptions en vigueur

| Outil | Règle | Justification | Fichier |
|---|---|---|---|
| OWASP ZAP | 10049 – Non-Storable Content | Comportement voulu : `Cache-Control: no-store` empêche la mise en cache de données | `policies/zap-rules.tsv` |

## 5. Protection de la chaîne

- Branche `main` protégée : Pull Request obligatoire, 5 contrôles requis, aucun contournement (administrateurs inclus), force push et suppression interdits.
- Moindre privilège : `GITHUB_TOKEN` en lecture seule par défaut ; seul le job de publication a `packages: write` et `id-token: write`.
- Aucun secret statique : signature Cosign *keyless* via OIDC GitHub.
- Image de base verrouillée par empreinte sha256.
- Dépendances mises à jour automatiquement par Dependabot ; chaque mise à jour passe par le pipeline complet.
- Évaluation continue du dépôt par OpenSSF Scorecard.

## 6. Révision
Cette politique est revue à chaque ajout d'outil dans le pipeline ou à chaque changement de seuil.
