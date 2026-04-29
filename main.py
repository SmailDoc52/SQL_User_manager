import os
import psycopg2
from dotenv import load_dotenv


class DBManager():
    
    def __init__(self, db_name, db_user, db_password):
        self.db_name = db_name
        self.db_user = db_user
        self.db_password = db_password
        
    def connect_bd(self):
        with psycopg2.connect(database=self.db_name, user=self.db_user, password=self.db_password) as conn:
            return conn
    
    def create_table(self, conn):
        with conn.cursor() as cur:
            cur.execute("""
                        CREATE TABLE IF NOT EXISTS users(
                            user_id SERIAL PRIMARY KEY,
                            first_name VARCHAR(30) NOT NULL,
                            second_name VARCHAR(30) NOT NULL,
                            email VARCHAR(50) UNIQUE NOT NULL
                        );
                                
                        CREATE TABLE IF NOT EXISTS phone(
                            id SERIAL PRIMARY KEY,
                            user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
                            phone_number VARCHAR(20)
                        );
                        """)
            
    def create_user(self, conn, first_name, second_name, email, phone_number=None):
        with conn.cursor() as cur:
            cur.execute("""
                        INSERT INTO users (first_name, second_name, email)
                        VALUES (%s, %s, %s)
                        RETURNING user_id;
                        """, (first_name, second_name, email, ))
            user_id = cur.fetchone()[0]
            if phone_number:
                cur.execute("""
                            INSERT INTO phone (user_id, phone_number)
                            VALUES (%s, %s);
                            """, (user_id, phone_number,))
    
    def add_phone_number(self, conn, user_id, phone_number):
        with conn.cursor() as cur:
            cur.execute("""
                        INSERT INTO phone (user_id, phone_number)
                        VALUES (%s, %s)
                        """, (user_id, phone_number,))
            
    def delete_phone(self, conn, user_id, phone_id):
            with conn.cursor() as cur:
                cur.execute("""
                            DELETE FROM phone
                            WHERE user_id = %s AND id = %s;
                            """, (user_id, phone_id,))

    def delete_user(self, conn, user_id):
        with conn.cursor() as cur:
            cur.execute("""
                            DELETE FROM users
                            WHERE user_id = %s;
                            """, (user_id,))

            
    def find_user(self, conn, user_id=None, first_name=None, second_name=None, email=None, phone_number=None):
        with conn.cursor() as cur:
            cur.execute("""
                            SELECT u.user_id, u.first_name, u.second_name, u.email, p.phone_number
                            FROM users u
                                LEFT JOIN phone p
                                    ON u.user_id = p.user_id
                            WHERE u.user_id = %s 
                                OR u.first_name = %s 
                                OR u.second_name = %s
                                OR u.email = %s
                                OR p.phone_number = %s;
                            """, (user_id, first_name, second_name, email, phone_number, ))
            print(cur.fetchall())

    def edit_user(self, conn, user_id, first_name=None, second_name=None, email=None, phone_number=None):
        params = {
            "user_id": user_id,
            "first_name": first_name,
            "second_name": second_name,
            "email": email,
            "phone_number": phone_number
        }
        with conn.cursor() as cur:
            cur.execute("""
                        UPDATE users
                        SET first_name = %(first_name)s
                        WHERE user_id = %(user_id)s AND %(first_name)s IS NOT NULL;
                                
                        UPDATE users
                        SET second_name = %(second_name)s
                        WHERE user_id = %(user_id)s AND %(second_name)s IS NOT NULL;
                                
                        UPDATE users
                        SET email = %(email)s
                        WHERE user_id = %(user_id)s AND %(email)s IS NOT NULL;

                        UPDATE phone
                        SET phone_number = %(phone_number)s
                        WHERE user_id = %(user_id)s AND %(phone_number)s IS NOT NULL;                            
                        """, params)

            

if __name__ == '__main__':
    
    load_dotenv()
    
    db_name = os.getenv('DB_NAME')
    db_user = os.getenv('DB_USER')
    db_password = os.getenv('DB_PASSWORD')
    
    db_manager = DBManager(db_name, db_user, db_password)
    try:
        with psycopg2.connect(database=db_name, user=db_user, password=db_password) as conn:
            db_manager.create_table(conn)
            db_manager.create_user(conn, 'Alexander', 'Zborovskiy', 'SmailDoc52@gmail.com', '+79522984188')
            db_manager.create_user(conn, 'Andrey', 'Zborovskiy', 'Ander@gmail.com')
            db_manager.create_user(conn, 'Boria', 'Hovekow', 'BorisPICJ@yandex.ru', '+79113155448')
            db_manager.add_phone_number(conn, 1, '+79326547473')
            db_manager.add_phone_number(conn, 5, '+79326547473')
            db_manager.delete_phone(conn, 1, 3)
            db_manager.delete_user(conn, 1)
            db_manager.find_user(conn, second_name="Zborovskiy")
            db_manager.edit_user(conn, 3, first_name="Alina", second_name="Dremova", email="Alina@email.com", phone_number="+79523332212")
    except psycopg2.OperationalError as e:
            print(f"Ошибка подключения к {db_name}: {str(e).strip('\n')}")
    except psycopg2.ProgrammingError as e:
            print(f"Ошибка в синтаксисе: {str(e).strip('\n')}")
    except Exception as e:
            print(f"Ошибка: {str(e).strip('\n')}")
