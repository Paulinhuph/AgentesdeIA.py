import mysql.connector
from mysql.connector import MySQLConnection
import os
from dotenv import load_dotenv

load_dotenv() # Isso carrega as variáveis do arquivo .env para a memória

host = os.getenv("DB_HOST")
class Datamanager():
    def __init__(self):
        self.connection = None
        self.host = os.getenv("DB_HOST")
        self.user = os.getenv("DB_USER")
        self.password = os.getenv("DB_PASS")
        self.database = os.getenv("DB_NAME")
        try: 
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            print("Conexão estabelecida via TCP/IP! ✅")
        except Exception as e:
            print(f"Erro ao conectar: {e}")
        
             
    def execute_query(self, query):
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query)
            resultado = cursor.fetchall() # Guardamos o que o banco enviou
            cursor.close() # Fechamento do Mensageiro
            return resultado # Retorna o resultado
        except Exception as e:
            return f"Erro na execução: {e}"
        
# database.py
if __name__ == "__main__":
    db = Datamanager()