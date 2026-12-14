# Politique de sécurité

## Signaler une vulnérabilité
Merci de ne pas ouvrir de ticket public pour une faille de sécurité.
Contactez la responsable du projet : raisskhawla85@gmail.com

Nous nous engageons à :
- accuser réception sous 72 heures ;
- proposer un correctif ou une mesure de contournement dans les meilleurs délais.

## Contrôles de sécurité automatiques
Chaque modification est vérifiée par la chaîne CI/CD :
- détection de secrets (Gitleaks) ;
- analyse statique du code (Bandit, Semgrep) ;
- analyse des dépendances (Trivy) ;
- analyse de l'image Docker (Hadolint, Trivy) ;
- signature de l'image (Cosign) et SBOM (Syft) ;
- test dynamique de l'application (OWASP ZAP).

Seuls les seuils CRITICAL et HIGH sont bloquants.
