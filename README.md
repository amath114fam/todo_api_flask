# API Todo

API REST de gestion des tâches, développée avec Flask et Flask-SQLAlchemy. Les échanges se font en JSON, les données sont stockées dans SQLite et la documentation interactive est fournie par Swagger (Flasgger).

## Fonctionnalités

- Lister toutes les tâches
- Consulter une tâche
- Créer, modifier et supprimer une tâche
- Valider les données reçues
- Tester l'API depuis Swagger

## Prérequis

- Python 3
- pip

## Installation

Depuis le dossier du projet, créer un environnement virtuel :

```bash
python -m venv venv
```

L'activer :

- Windows : `venv\Scripts\activate`
- Linux / macOS : `source venv/bin/activate`

Installer les dépendances :

```bash
pip install flask flask-sqlalchemy flasgger
```

## Lancement

```bash
flask --app app run --debug
```

- API : `http://127.0.0.1:5000/api/tasks/`
- Swagger : `http://127.0.0.1:5000/apidocs/`

La base `todo.db` est créée automatiquement dans le dossier `instance/`.

## Modèle Task

- `id` : entier, généré automatiquement
- `title` : texte, obligatoire, 100 caractères maximum
- `done` : booléen, `false` par défaut

## Routes

- `GET /api/tasks/` : lister les tâches (200)
- `GET /api/tasks/<id>` : consulter une tâche (200, 404)
- `POST /api/tasks/` : créer une tâche (201, 400)
- `PUT /api/tasks/<id>` : modifier une tâche (200, 400, 404)
- `DELETE /api/tasks/<id>` : supprimer une tâche (204, 404)

Pour `PUT`, le champ `title` est obligatoire. Le champ `done` est facultatif : s'il est absent, sa valeur ne change pas.

## Exemples

Créer une tâche (syntaxe Linux / macOS / Git Bash) :

```bash
curl -X POST http://127.0.0.1:5000/api/tasks/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Apprendre Flask"}'
```

Réponse (201) :

```json
{
  "id": 1,
  "title": "Apprendre Flask",
  "done": false
}
```

Marquer la tâche comme faite :

```bash
curl -X PUT http://127.0.0.1:5000/api/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"title": "Apprendre Flask", "done": true}'
```

Supprimer la tâche :

```bash
curl -X DELETE http://127.0.0.1:5000/api/tasks/1
```

## Erreurs

Les erreurs gérées par les routes sont renvoyées en JSON :

```json
{
  "error": "Tâche introuvable"
}
```

## Auteur

Amath_Code