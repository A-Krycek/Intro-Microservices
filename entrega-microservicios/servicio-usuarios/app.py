import os
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)
ARCHIVO_DB = os.environ.get("SQLITE_FILE", "/datos/users.db")
os.makedirs(os.path.dirname(ARCHIVO_DB), exist_ok=True)

def abrir_conexion():
    cx = sqlite3.connect(ARCHIVO_DB)
    cx.row_factory = sqlite3.Row
    return cx

def init_db():
    with abrir_conexion() as cx:
        cx.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                correo TEXT NOT NULL,
                credencial TEXT NOT NULL
            )
        """)

init_db()

@app.get("/status")
def status():
    return jsonify({"activo": True, "modulo": "users", "puerto": 8000})

@app.route("/users", methods=["POST"])
@app.route("/usuarios", methods=["POST"])
def registrar_usuario():
    datos = request.get_json(silent=True) or {}
    nombre = datos.get("nombre") or datos.get("name")
    correo = datos.get("correo") or datos.get("email")
    credencial = datos.get("credencial") or datos.get("password")
    if not nombre or not correo or not credencial:
        return jsonify({"mensaje": "Faltan campos: nombre, correo y credencial"}), 400

    with abrir_conexion() as cx:
        cursor = cx.execute(
            "INSERT INTO usuarios (nombre, correo, credencial) VALUES (?, ?, ?)",
            (nombre, correo, credencial)
        )
        cx.commit()
        nuevo_id = cursor.lastrowid
    return jsonify({"id": nuevo_id, "nombre": nombre, "correo": correo}), 201

@app.route("/users", methods=["GET"])
@app.route("/usuarios", methods=["GET"])
def obtener_todos():
    with abrir_conexion() as cx:
        filas = cx.execute("SELECT id, nombre, correo FROM usuarios").fetchall()
        return jsonify([dict(fila) for fila in filas])

@app.route("/users/<int:user_id>", methods=["GET"])
@app.route("/usuarios/<int:user_id>", methods=["GET"])
def obtener_por_id(user_id):
    with abrir_conexion() as cx:
        fila = cx.execute("SELECT id, nombre, correo FROM usuarios WHERE id = ?", (user_id,)).fetchone()
        if fila is None:
            return jsonify({"mensaje": "No existe ese usuario"}), 404
        return jsonify(dict(fila))

@app.route("/users/<int:user_id>", methods=["PUT"])
@app.route("/usuarios/<int:user_id>", methods=["PUT"])
def modificar_usuario(user_id):
    datos = request.get_json(silent=True) or {}
    nombre = datos.get("nombre") or datos.get("name")
    correo = datos.get("correo") or datos.get("email")
    credencial = datos.get("credencial") or datos.get("password")
    if not nombre or not correo or not credencial:
        return jsonify({"mensaje": "Faltan campos para actualizar"}), 400

    with abrir_conexion() as cx:
        cursor = cx.execute(
            "UPDATE usuarios SET nombre = ?, correo = ?, credencial = ? WHERE id = ?",
            (nombre, correo, credencial, user_id)
        )
        cx.commit()
        if cursor.rowcount == 0:
            return jsonify({"mensaje": "No existe ese usuario"}), 404
    return jsonify({"id": user_id, "nombre": nombre, "correo": correo})

@app.route("/users/<int:user_id>", methods=["DELETE"])
@app.route("/usuarios/<int:user_id>", methods=["DELETE"])
def borrar_usuario(user_id):
    with abrir_conexion() as cx:
        cursor = cx.execute("DELETE FROM usuarios WHERE id = ?", (user_id,))
        cx.commit()
        if cursor.rowcount == 0:
            return jsonify({"mensaje": "No existe ese usuario"}), 404
    return jsonify({"mensaje": "Registro borrado correctamente"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
