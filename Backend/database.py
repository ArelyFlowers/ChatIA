import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

# Cargar variables del archivo .env
load_dotenv()

def get_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", "ArelyFlor89"),
            database=os.getenv("DB_NAME", "chat_ia")
        )
        return connection
    except Error as e:
        print("❌ Error al conectar con la base de datos:", e)
        return None
    
class Database:
    users = []

    @classmethod
    def add_user(cls, user):
        user.id = len(cls.users) + 1
        cls.users.append(user)
        return user

    @classmethod
    def find_user_by_email(cls, email):
        for user in cls.users:
            if user.email == email:
                return user
        return None
