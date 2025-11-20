# Backend/services/session_service.py
from database import get_connection
from datetime import datetime

class SessionService:

    @staticmethod
    def create_session(usuario_id: int, titulo: str):
        conn = get_connection()
        if not conn:
            raise Exception("No se pudo conectar a la base de datos")

        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "INSERT INTO Sesion (usuario_id, titulo, fecha_inicio) VALUES (%s, %s, %s)",
                (usuario_id, titulo, datetime.utcnow())
            )
            conn.commit()
            session_id = cursor.lastrowid

            return {
                "id": session_id,
                "usuario_id": usuario_id,
                "titulo": titulo,
                "fecha_inicio": datetime.utcnow().isoformat()
            }
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_user_sessions(usuario_id: int):
        conn = get_connection()
        if not conn:
            raise Exception("No se pudo conectar a la base de datos")

        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id, titulo, fecha_inicio FROM Sesion WHERE usuario_id = %s ORDER BY fecha_inicio DESC",
                (usuario_id,)
            )
            sesiones = cursor.fetchall()
            return sesiones
        finally:
            cursor.close()
            conn.close()
