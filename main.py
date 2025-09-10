from Login import AutoCareLogin
from database import DatabaseManager

if __name__ == "__main__":
    db = DatabaseManager()
    db.initialize_database()
    app = AutoCareLogin()
    app.ejecutar()
