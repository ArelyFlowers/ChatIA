# backend/services/auth_service.py
import jwt
from datetime import datetime, timedelta

# Clave secreta (en producción guárdala como variable de entorno)
SECRET_KEY = "clave_super_secreta_de_arely"

class AuthService:
    @staticmethod
    def generate_token(user_id: int, email: str) -> str:
        """
        Genera un token JWT que expira en 1 hora.
        """
        payload = {
            "user_id": user_id,
            "email": email,
            "exp": datetime.utcnow() + timedelta(hours=1)
        }
        token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
        return token

    @staticmethod
    def verify_token(token: str):
        """
        Verifica un token JWT y devuelve los datos del usuario.
        """
        try:
            decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            return decoded
        except jwt.ExpiredSignatureError:
            raise ValueError("El token ha expirado")
        except jwt.InvalidTokenError:
            raise ValueError("Token inválido")
