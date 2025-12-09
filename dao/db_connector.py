import mysql.connector
from mysql.connector import pooling
from config import Config
class DBConnector:
    def __init__(self):
        self.db_config = {
            "host": Config.MYSQL_HOST,
            "user": Config.MYSQL_USER,
            "password": Config.MYSQL_PASSWORD,
            "database": Config.MYSQL_DATABASE
        }
        try:
            self.pool = pooling.MySQLConnectionPool(
                pool_name="game_pool",
                pool_size=Config.POOL_SIZE,
                **self.db_config
            )
            print("База даних підключена успішно! Пул з'єднань створено.")
        
        except mysql.connector.Error as err:
            print(f"Помилка підключення до MySQL: {err}")
            self.pool = None
    def get_connection(self):
        if self.pool:
            return self.pool.get_connection()
        return None
connector = DBConnector()
