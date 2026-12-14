# Image minimale : moins de programmes = moins de failles
FROM python:3.11-slim

WORKDIR /app

# Installer les dépendances sans garder de cache inutile
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Créer un utilisateur sans pouvoirs et l'utiliser (pas de root)
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

ENV APP_HOST=0.0.0.0
EXPOSE 5000

# Vérifier régulièrement que l'app répond
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health')" || exit 1

CMD ["python", "app.py"]
