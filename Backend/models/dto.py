from dataclasses import dataclass, field, asdict
from datetime import datetime
import re
from typing import Optional, Dict, Any


EMAIL_RE = re.compile(r"^[^@]+@[^@]+\.[^@]+$")


@dataclass
class CredentialsDTO:
    """
    DTO representando las credenciales enviadas desde el cliente
    (registro o login).
    Campos esperados en el JSON de entrada:
      - nombre: Optional[str]  (requerido para registro)
      - email: str
      - password: str
    """
    email: str
    password: str
    nombre: Optional[str] = None

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "CredentialsDTO":
        """
        Crea CredentialsDTO a partir de un dict (por ejemplo request.json).
        No realiza hashing ni persistencia — solo transporte y validación básica.
        """
        email = data.get("email") or data.get("correo") or ""
        password = data.get("password") or data.get("contrasena") or data.get("contraseña") or ""
        nombre = data.get("nombre") or data.get("username") or data.get("user") or None
        return CredentialsDTO(email=email.strip(), password=password, nombre=nombre and nombre.strip())

    def validate_for_registration(self) -> None:
        """
        Validaciones mínimas para registro. Lanza ValueError con mensaje claro si falla.
        - email válido
        - password con longitud mínima (ej. 6)
        - nombre presente
        """
        if not self.nombre:
            raise ValueError("El campo 'nombre' es requerido para el registro.")
        self._validate_email_and_password()

    def validate_for_login(self) -> None:
        """
        Validaciones mínimas para login (no requiere nombre).
        """
        self._validate_email_and_password()

    def _validate_email_and_password(self) -> None:
        if not self.email:
            raise ValueError("El campo 'email' es requerido.")
        if not EMAIL_RE.match(self.email):
            raise ValueError("Formato de correo inválido.")
        if not self.password:
            raise ValueError("El campo 'password' es requerido.")
        if len(self.password) < 6:
            raise ValueError("La contraseña debe tener al menos 6 caracteres.")


@dataclass
class UserDTO:
    """
    DTO que representa a un usuario tal como se transmite entre capas o se
    devuelve al cliente (sin el password en texto claro).
    Campos:
      - id: Optional[int] (puede ser None antes de persistir)
      - nombre: str
      - email: str
      - fecha_registro: datetime
    """
    id: Optional[int]
    nombre: str
    email: str
    fecha_registro: datetime = field(default_factory=datetime.utcnow)
    # puedes añadir campos extra como 'is_active', 'last_login', etc.

    @staticmethod
    def from_db_row(row: Dict[str, Any]) -> "UserDTO":
        """
        Crea UserDTO a partir de una fila devuelta por la BD (row como dict).
        Asegúrate que la fila contenga claves: id, nombre, email, fecha_registro.
        """
        fecha = row.get("fecha_registro") or row.get("created_at") or row.get("fecha") or None
        if isinstance(fecha, str):
            # intentando parse simple ISO — en producción usa parser robusto
            try:
                fecha = datetime.fromisoformat(fecha)
            except Exception:
                fecha = datetime.utcnow()
        elif fecha is None:
            fecha = datetime.utcnow()

        return UserDTO(
            id=int(row.get("id")) if row.get("id") is not None else None,
            nombre=str(row.get("nombre") or row.get("name") or ""),
            email=str(row.get("email") or ""),
            fecha_registro=fecha
        )

    def to_dict(self) -> Dict[str, Any]:
        """
        Serializa el DTO a dict seguro para enviar al cliente.
        """
        d = asdict(self)
        # convierte datetime a ISO string
        d["fecha_registro"] = self.fecha_registro.isoformat()
        return d
