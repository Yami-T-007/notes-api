from flask import Flask, jsonify, request
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = "my_notes_app_testing_secret_key"
jwt = JWTManager(app)

#database
users = []
notes = []

#login authuentication

@app.route("/auth/register", methods=["POST"])
def register():
    body = request.get_json()
    if not body or not body.get("username") or not body.get("password"):
        return jsonify({"success": False, "message": "username and password required"}), 400

    if any(u["username"] == body["username"] for u in users):
        return jsonify({"success": False, "message": "Username already exists"}), 409

    new_user = {
        "id": len(users) + 1,
        "username": body["username"],
        "password": generate_password_hash(body["password"])
    }
    users.append(new_user)
    return jsonify({"success": True, "message": "Account created!"}), 201


@app.route("/auth/login", methods=["POST"])
def login():
    body = request.get_json()
    if not body or not body.get("username") or not body.get("password"):
        return jsonify({"success": False, "message": "username and password required"}), 400

    user = next((u for u in users if u["username"] == body["username"]), None)
    if not user or not check_password_hash(user["password"], body["password"]):
        return jsonify({"success": False, "message": "Invalid credentials"}), 401

    token = create_access_token(identity=str(user["id"]))
    return jsonify({"success": True, "token": token})


# Notes

@app.route("/notes", methods=["GET"])
@jwt_required()
def get_notes():
    user_id = int(get_jwt_identity())
    user_notes = [n for n in notes if n["user_id"] == user_id]
    return jsonify({"success": True, "data": user_notes})


@app.route("/notes", methods=["POST"])
@jwt_required()
def create_note():
    user_id = int(get_jwt_identity())
    body = request.get_json()
    if not body or not body.get("title"):
        return jsonify({"success": False, "message": "title is required"}), 400

    note = {
        "id": len(notes) + 1,
        "user_id": user_id,
        "title": body["title"],
        "content": body.get("content", "")
    }
    notes.append(note)
    return jsonify({"success": True, "data": note}), 201


@app.route("/notes/<int:note_id>", methods=["PUT"])
@jwt_required()
def update_note(note_id):
    user_id = int(get_jwt_identity())
    note = next((n for n in notes if n["id"] == note_id and n["user_id"] == user_id), None)
    if not note:
        return jsonify({"success": False, "message": "Note not found"}), 404

    body = request.get_json()
    note["title"] = body.get("title", note["title"])
    note["content"] = body.get("content", note["content"])
    return jsonify({"success": True, "data": note})


@app.route("/notes/<int:note_id>", methods=["DELETE"])
@jwt_required()
def delete_note(note_id):
    user_id = int(get_jwt_identity())
    note = next((n for n in notes if n["id"] == note_id and n["user_id"] == user_id), None)
    if not note:
        return jsonify({"success": False, "message": "Note not found"}), 404

    notes.remove(note)
    return jsonify({"success": True, "message": "Note deleted"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)