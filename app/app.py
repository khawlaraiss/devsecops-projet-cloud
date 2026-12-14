import os
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)
DB = "notes.db"


def init_db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, title TEXT)")
    con.commit()
    con.close()


init_db()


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
    # CORRIGÉ : l'adresse d'écoute vient de la configuration (127.0.0.1 par défaut)
    app.run(host=os.environ.get("APP_HOST", "127.0.0.1"), port=5000)
