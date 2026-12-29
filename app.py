from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flasgger import Swagger

app = Flask(__name__)

# Où se trouve la base : un fichier SQLite todo.db (créé dans le dossier instance/)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///todo.db"

# db relie la base de données à l'application
db = SQLAlchemy(app)

# Description générale de l'API + un schéma "Task" réutilisable dans les routes
template = {
    "swagger": "2.0",
    "info": {
        "title": "API Todo",
        "description": "API REST de gestion des tâches",
        "version": "1.0.0",
    },
    "definitions": {
        "Task": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "example": 1},
                "title": {"type": "string", "example": "Apprendre Flask"},
                "done": {"type": "boolean", "example": False},
            },
        }
    },
}

# Active Swagger : la page sera disponible sur /apidocs/
swagger = Swagger(app, template=template)


# ---------- Modèle ----------
# Une classe = une table. Ici la table s'appellera "task"
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)             # identifiant unique, auto-incrémenté
    title = db.Column(db.String(100), nullable=False)        # nullable=False : le titre est obligatoire
    done = db.Column(db.Boolean, default=False, nullable=False)  # une tâche est "non faite" par défaut

    def to_dict(self):
        # Transforme l'objet en dictionnaire, que jsonify saura convertir en JSON
        return {
            "id": self.id,
            "title": self.title,
            "done": self.done,
        }


# Crée la table si elle n'existe pas encore
with app.app_context():
    db.create_all()



# ---------- Validation (partagée par POST et PUT) ----------
def validate_task_data(data):
    """Vérifie le JSON reçu. Retourne (title, done, erreur)."""
    # 1. Le corps doit être un objet JSON
    if not isinstance(data, dict):
        return None, None, "Le corps de la requête doit être un objet JSON"

    # 2. Le titre est obligatoire, doit être du texte, et non vide
    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        return None, None, "Le champ 'title' est obligatoire"

    title = title.strip()
    if len(title) > 100:
        return None, None, "Le titre ne doit pas dépasser 100 caractères"

    # 3. 'done' est facultatif : None signifie "non fourni"
    done = data.get("done")
    if done is not None and not isinstance(done, bool):
        return None, None, "Le champ 'done' doit être true ou false"

    # Tout est valide : l'erreur vaut None
    return title, done, None


# ---------- Routes ----------
# ---------- Lister toutes les tâches ----------
@app.route("/api/tasks/", methods=["GET"])
def list_tasks():
    """Lister toutes les tâches
    ---
    responses:
      200:
        description: OK
    """
    tasks = db.session.execute(db.select(Task).order_by(Task.id)).scalars().all()
    return jsonify([task.to_dict() for task in tasks]), 200


# ---------- Consulter une seule tâche ----------
@app.route("/api/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    """Consulter une tâche
    ---
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
        description: Identifiant de la tâche
    responses:
      200:
        description: La tâche demandée
      404:
        description: Tâche introuvable
    """
    task = db.session.get(Task, task_id)

    if task is None:
        return jsonify({"error": "Tâche introuvable"}), 404

    return jsonify(task.to_dict()), 200

@app.route("/api/tasks/", methods=["POST"])
def create_task():
    """Créer une tâche
    ---
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - title
          properties:
            title:
              type: string
              example: Réviser le cours de Flask
            done:
              type: boolean
              example: false
    responses:
      201:
        description: Tâche créée
      400:
        description: Données invalides
    """
    # silent=True : si le JSON est absent ou cassé, on obtient None
    # au lieu d'une erreur HTML automatique de Flask
    title, done, error = validate_task_data(request.get_json(silent=True))

    if error:
        return jsonify({"error": error}), 400

    # done vaut None s'il n'est pas fourni : bool(None) donne False
    task = Task(title=title, done=bool(done))
    db.session.add(task)
    db.session.commit()

    return jsonify(task.to_dict()), 201


@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    """Modifier une tâche
    ---
    tags:
      - Tâches
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
        description: Identifiant de la tâche
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - title
          properties:
            title:
              type: string
              example: Réviser le cours de Flask (modifié)
            done:
              type: boolean
              example: true
    responses:
      200:
        description: Tâche modifiée
        schema:
          $ref: '#/definitions/Task'
      400:
        description: Données invalides
      404:
        description: Tâche introuvable
    """
    # 1. La tâche existe-t-elle ? Sinon 404
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify({"error": "Tâche introuvable"}), 404

    # 2. Les données sont-elles valides ? Sinon 400
    title, done, error = validate_task_data(request.get_json(silent=True))
    if error:
        return jsonify({"error": error}), 400

    # 3. On modifie l'objet existant
    task.title = title
    if done is not None:        # on ne touche à 'done' que s'il a été envoyé
        task.done = done

    # Pas de db.session.add : l'objet vient déjà de la base, commit suffit
    db.session.commit()

    return jsonify(task.to_dict()), 200

@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    """Supprimer une tâche
    ---
    tags:
      - Tâches
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
        description: Identifiant de la tâche
    responses:
      204:
        description: Tâche supprimée (aucun contenu renvoyé)
      404:
        description: Tâche introuvable
    """
    # 1. La tâche existe-t-elle ? Sinon 404
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify({"error": "Tâche introuvable"}), 404

    # 2. On marque l'objet comme à supprimer, puis commit exécute la suppression
    db.session.delete(task)
    db.session.commit()

    # 3. 204 : succès, sans corps. La chaîne vide est le corps de la réponse
    return "", 204