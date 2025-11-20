import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify
from models.dto import CredentialsDTO
from services.user_service import UserService
from services.auth_service import AuthService
from services.session_service import SessionService
from services.message_service import MessageService
from services.auth_middleware import token_required

app = Flask(__name__)

#REGISTRO 
@app.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json() or {}
        credentials = CredentialsDTO.from_dict(data)
        credentials.validate_for_registration()

        user = UserService.create_user(credentials)
        return jsonify({
            "ok": True,
            "message": "Usuario registrado exitosamente",
            "user": user.to_dict()
        }), 201

    except ValueError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Error interno: {e}"}), 500


#LOGIN 
@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json() or {}
        email = data.get("email")
        password = data.get("password")

        if not email or not password:
            raise ValueError("Email y contraseña son requeridos")

        user = UserService.authenticate_user(email, password)
        if user:
            token = AuthService.generate_token(user.id, user.email)
            return jsonify({
                "ok": True,
                "message": "Inicio de sesión exitoso",
                "token": token,
                "user": user.to_dict()
            }), 200
        else:
            return jsonify({"ok": False, "error": "Credenciales inválidas"}), 401

    except ValueError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Error interno: {e}"}), 500


#SESIONES
@app.route('/sesiones', methods=['GET'])
@token_required
def listar_sesiones():
    user_id = request.user_id
    sesiones = SessionService.get_user_sessions(user_id)
    return jsonify({"ok": True, "sesiones": sesiones}), 200


@app.route('/sesiones', methods=['POST'])
@token_required
def crear_sesion():
    user_id = request.user_id
    data = request.get_json() or {}
    titulo = data.get("titulo", "Nueva sesión")

    sesion = SessionService.create_session(user_id, titulo)
    return jsonify({"ok": True, "sesion": sesion}), 201


#MENSAJES
@app.route('/mensajes/<int:sesion_id>', methods=['GET'])
@token_required
def listar_mensajes(sesion_id):
    mensajes = MessageService.get_messages_by_session(sesion_id)
    return jsonify({"ok": True, "mensajes": mensajes}), 200


@app.route('/mensajes', methods=['POST'])
@token_required
def enviar_mensaje():
    data = request.get_json() or {}
    user_id = request.user_id
    sesion_id = data.get("sesion_id")
    contenido = data.get("contenido")

    if not sesion_id or not contenido:
        return jsonify({"ok": False, "error": "Datos incompletos"}), 400

    mensaje = MessageService.create_message(sesion_id, contenido, f"usuario_{user_id}")
    return jsonify({"ok": True, "mensaje": mensaje}), 201    


#CRUD DE USUARIOS
@app.route('/usuarios/<int:user_id>', methods=['GET'])
@token_required
def obtener_usuario(user_id):
    try:
        usuario = UserService.get_user(user_id)
        return jsonify({"ok": True, "usuario": usuario.to_dict()}), 200
    except ValueError as e:
        return jsonify({"ok": False, "error": str(e)}), 404


@app.route('/usuarios/<int:user_id>', methods=['PUT'])
@token_required
def actualizar_usuario(user_id):
    try:
        data = request.get_json() or {}
        usuario = UserService.update_user(user_id, data)
        return jsonify({"ok": True, "usuario": usuario.to_dict()}), 200
    except ValueError as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@app.route('/usuarios/<int:user_id>', methods=['DELETE'])
@token_required
def eliminar_usuario(user_id):
    try:
        UserService.delete_user(user_id)
        return jsonify({"ok": True, "message": "Usuario eliminado correctamente"}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


# EJECUCIÓN DEL SERVIDOR
if __name__ == '__main__':
    app.run(debug=True)
