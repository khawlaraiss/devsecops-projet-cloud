# Image minimale, verrouillée par son empreinte (hash) : impossible de la remplacer en douce
FROM python:3.15-slim@sha256:b70a7fb3e60ceaf202ec9643be7d05cfddd334840ec58c54cda64242d743e41d

# Appliquer les correctifs de sécurité du système (ex : OpenSSL)
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Installer les dépendances, puis supprimer les outils d'installation inutiles (setuptools, wheel)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && pip uninstall -y setuptools wheel

COPY . .

# Créer un utilisateur sans pouvoirs (numéro 10001) et l'utiliser (pas de root)
RUN useradd --uid 10001 --create-home appuser && chown -R 10001 /app
USER 10001

EXPOSE 5000

# Vérifier régulièrement que l'app répond
HEALTHCHECK CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health')"]

# Serveur de production (gunicorn) au lieu du serveur de développement Flask
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
