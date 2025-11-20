# backend/services/user_service.py

import bcrypt
from models.dto import CredentialsDTO, UserDTO
from database import get_connection
from datetime import datetime


class UserService:

    # ---------------------------------------------------------
    # CREATE USER
    # ---------------------------------------------------------
    @staticmethod
    def create_user(credentials: CredentialsDTO) -> UserDTO:
        """
        Crea un nuevo usuario en la base de datos.
        """
        conn = get_connection()
        if not conn:
            raise Exception("No se pudo conectar a la base de datos.")

        try:
            cursor = conn.cursor(dictionary=True)

            # Verificar email
            cursor.execute("SELECT * FROM Usuario WHERE email = %s", (credentials.email,))
            existing_user = cursor.fetchone()
            if existing_user:
                raise ValueError("El correo ya está registrado.")

            # Hashear password
            hashed_password = bcrypt.hashpw(credentials.password.encode('utf-8'), bcrypt.gensalt())

            # Insertar usuario
            cursor.execute(
                """
                INSERT INTO Usuario (nombre, email, password_hash, fecha_registro)
                VALUES (%s, %s, %s, %s)
                """,
                (credentials.nombre, credentials.email, hashed_password, datetime.utcnow())
            )
            conn.commit()

            user_id = cursor.lastrowid

            # Crear DTO
            return UserDTO(
                id=user_id,
                nombre=credentials.nombre,
                email=credentials.email,
                fecha_registro=datetime.utcnow()
            )

        finally:
            cursor.close()
            conn.close()

    # ---------------------------------------------------------
    # LOGIN / AUTHENTICATE
    # ---------------------------------------------------------
    @staticmethod
    def authenticate_user(email: str, password: str) -> UserDTO | None:
        """
        Autentica un usuario comparando contraseñas con bcrypt.
        """
        conn = get_connection()
        if not conn:
            raise Exception("No se pudo conectar a la base de datos.")

        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM Usuario WHERE email = %s", (email,))
            user = cursor.fetchone()

            if user and bcrypt.checkpw(password.encode('utf-8'), user["password_hash"].encode('utf-8')):
                return UserDTO(
                    id=user["id"],
                    nombre=user["nombre"],
                    email=user["email"],
                    fecha_registro=user["fecha_registro"]
                )

            return None

        finally:
            cursor.close()
            conn.close()

    # ---------------------------------------------------------
    # GET USER BY ID
    # ---------------------------------------------------------
    @staticmethod
    def get_user(user_id):
        """
        Obtiene un usuario por ID
        """
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT id, nombre, email, fecha_registro FROM Usuario WHERE id = %s",
            (user_id,)
        )
        row = cursor.fetchone()
        conn.close()

        if not row:
            raise ValueError("Usuario no encontrado")

        return UserDTO(
            id=row["id"],
            nombre=row["nombre"],
            email=row["email"],
            fecha_registro=row["fecha_registro"]
        )

    # ---------------------------------------------------------
    # UPDATE USER
    # ---------------------------------------------------------
    @staticmethod
    def update_user(user_id, data):
        """
        Actualiza un usuario.
        """
        conn = get_connection()
        cursor = conn.cursor()

        nombre = data.get("nombre")
        email = data.get("email")
        password = data.get("password")

        if not any([nombre, email, password]):
            raise ValueError("No hay datos para actualizar")

        updates = []
        params = []

        if nombre:
            updates.append("nombre = %s")
            params.append(nombre)

        if email:
            updates.append("email = %s")
            params.append(email)

        if password:
            hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            updates.append("password_hash = %s")
            params.append(hashed_pw)

        params.append(user_id)

        sql = f"UPDATE Usuario SET {', '.join(updates)} WHERE id = %s"
        cursor.execute(sql, tuple(params))
        conn.commit()

        # Recuperar usuario actualizado
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, nombre, email, fecha_registro FROM Usuario WHERE id = %s",
            (user_id,)
        )
        row = cursor.fetchone()
        conn.close()

        if not row:
            raise ValueError("Error al actualizar el usuario")

        return UserDTO(
            id=row["id"],
            nombre=row["nombre"],
            email=row["email"],
            fecha_registro=row["fecha_registro"]
        )

    # ---------------------------------------------------------
    # DELETE USER
    # ---------------------------------------------------------
    @staticmethod
    def delete_user(user_id):
        """
        Elimina un usuario por ID.
        """
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM Usuario WHERE id = %s", (user_id,))
        conn.commit()
        conn.close()

        return True
