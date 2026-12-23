import os
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)
# Chemin de la base configurable (Kubernetes : volume dédié, conteneur en lecture seule)
DB = os.environ.get("DB_PATH", "notes.db")


def init_db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, title TEXT)")
    con.commit()
    con.close()


init_db()


@app.after_request
def add_security_headers(response):
    # En-têtes de sécurité ajoutés à TOUTES les réponses (corrections DAST / OWASP ZAP)
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'"
    )
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
    response.headers["Cross-Origin-Embedder-Policy"] = "require-corp"
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.route("/")
def index():
    return "<h1>Notes App</h1><form action='/search'><input name='q'><button>Chercher</button></form>"


@app.route("/health")
def health():
    return {"status": "ok"}


@app.route("/api/notes", methods=["GET", "POST"])
def notes():
    con = sqlite3.connect(DB)
    if request.method == "POST":
        title = request.json.get("title", "")
        con.execute("INSERT INTO notes (title) VALUES (?)", (title,))
        con.commit()
    rows = con.execute("SELECT id, title FROM notes").fetchall()
    con.close()
    return jsonify([{"id": r[0], "title": r[1]} for r in rows])


@app.route("/search")
def search():
    q = request.args.get("q", "")
    con = sqlite3.connect(DB)
    # CORRIGÉ : requête paramétrée (le texte de l'utilisateur est traité comme une donnée, pas comme du SQL)
    rows = con.execute("SELECT id, title FROM notes WHERE title LIKE ?", (f"%{q}%",)).fetchall()
    con.close()
    return jsonify(rows)


if __name__ == "__main__":
    # Mode développement local uniquement
    app.run(host=os.environ.get("APP_HOST", "127.0.0.1"), port=5000)
