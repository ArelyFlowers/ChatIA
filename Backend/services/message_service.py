# Backend/services/message_service.py
from database import get_connection
from datetime import datetime

class MessageService:

    @staticmethod
    def create_message(sesion_id: int, contenido: str, remitente: str):
        conn = get_connection()
        if not conn:
            raise Exception("No se pudo conectar a la base de datos")

        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                """
                INSERT INTO Mensaje (sesion_id, contenido, remitente, fecha_envio)
                VALUES (%s, %s, %s, %s)
                """,
                (sesion_id, contenido, remitente, datetime.utcnow())
            )
            conn.commit()
            msg_id = cursor.lastrowid

            return {
                "id": msg_id,
                "sesion_id": sesion_id,
                "contenido": contenido,
                "remitente": remitente,
                "fecha_envio": datetime.utcnow().isoformat()
            }
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_messages_by_session(sesion_id: int):
        conn = get_connection()
        if not conn:
            raise Exception("No se pudo conectar a la base de datos")

        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id, contenido, remitente, fecha_envio FROM Mensaje WHERE sesion_id = %s ORDER BY fecha_envio ASC",
                (sesion_id,)
            )
            mensajes = cursor.fetchall()
            return mensajes
        finally:
            cursor.close()
            conn.close()
