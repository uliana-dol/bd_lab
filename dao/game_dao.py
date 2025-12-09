from .db_connector import connector
class GameDAO:
    def __init__(self):
        self.connector = connector
    def find_all(self):
        conn = None
        cursor = None
        games = []
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor(dictionary=True) 
            query = """
                SELECT 
                    g.idGames, g.name_game, g.date_of_issue, g.price, 
                    p.name AS publisher_name
                FROM games g
                JOIN publishers p ON g.Publishers_idPublishers = p.idPublishers
            """
            cursor.execute(query)
            games = cursor.fetchall()
        except Exception as e:
            print(f"Помилка при отриманні всіх ігор: {e}")
        finally:
            if cursor: cursor.close()
            if conn: conn.close()
        return games
    def create_game(self, game_data):
        conn = None
        cursor = None
        new_game_id = None
        query = """
            INSERT INTO games 
            (name_game, date_of_issue, price, Publishers_idPublishers)
            VALUES (%s, %s, %s, %s)
        """
        params = (
            game_data.get('name_game'),
            game_data.get('date_of_issue'),
            game_data.get('price'),
            game_data.get('Publishers_idPublishers')
        )
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor() 
            cursor.execute(query, params)
            conn.commit() 
            new_game_id = cursor.lastrowid
        except Exception as e:
            if conn: conn.rollback() 
            print(f"Помилка при створенні гри: {e}")
        finally:
            if cursor: cursor.close()
            if conn: conn.close()
        return new_game_id
    def update_game(self, game_id, game_data):
        conn = None
        cursor = None
        rows_affected = 0
        query = """
            UPDATE games 
            SET name_game = %s, date_of_issue = %s, price = %s, Publishers_idPublishers = %s
            WHERE idGames = %s
        """
        params = (
            game_data.get('name_game'),
            game_data.get('date_of_issue'),
            game_data.get('price'),
            game_data.get('Publishers_idPublishers'),
            game_id
        )
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            rows_affected = cursor.rowcount
        except Exception as e:
            if conn: conn.rollback()
            print(f"Помилка при оновленні гри {game_id}: {e}")
        finally:
            if cursor: cursor.close()
            if conn: conn.close()
        return rows_affected
    def delete_game(self, game_id):
        conn = None
        cursor = None
        rows_affected = 0
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor()
            query = "DELETE FROM games WHERE idGames = %s"
            cursor.execute(query, (game_id,))
            conn.commit()
            rows_affected = cursor.rowcount
        except Exception as e:
            if conn: conn.rollback()
            print(f"Помилка при видаленні гри {game_id}: {e}")
        finally:
            if cursor: cursor.close()
            if conn: conn.close()
        return rows_affected
    def get_game_genres(self, game_id):
        conn = None
        cursor = None
        genres = []
        query = """
            SELECT 
                g.name_game,
                GROUP_CONCAT(ge.genre_name SEPARATOR ', ') AS genres_list
            FROM games g
            JOIN games_has_genres ghg ON g.idGames = ghg.Games_idGames
            JOIN genres ge ON ghg.Genres_idGenres = ge.idGenres
            WHERE g.idGames = %s
            GROUP BY g.name_game
        """
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, (game_id,))
            genres = cursor.fetchone()
        except Exception as e:
            print(f"Помилка при отриманні жанрів для гри {game_id}: {e}")
        finally:
            if cursor: cursor.close()
            if conn: conn.close()
        return genres
    def get_publisher_games(self, publisher_id):
        conn = None
        cursor = None
        games = []
        query = """
            SELECT 
                p.name AS publisher_name,
                g.name_game,
                g.date_of_issue,
                g.price
            FROM publishers p
            JOIN games g ON p.idPublishers = g.Publishers_idPublishers
            WHERE p.idPublishers = %s
        """
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, (publisher_id,))
            games = cursor.fetchall()
        except Exception as e:
            print(f"Помилка при отриманні ігор для видавця {publisher_id}: {e}")
        finally:
            if cursor: cursor.close()
            if conn: conn.close()
        return games
    
    def call_insert_new_comment(self, game_id, comment_text):
        conn = None
        cursor = None
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor() 
            query = "CALL InsertNewComment(%s, %s)" # Виклик 2.a
            cursor.execute(query, (game_id, comment_text))
            conn.commit() 
            return True
        except Exception as e:
            if conn: conn.rollback() 
            # Тригер 1.1 може викликати помилку, якщо game_id не існує
            print(f"Помилка при виклику InsertNewComment: {e}") 
            return False
        finally:
            if cursor: cursor.close()
            if conn: conn.close()

    def call_link_game_to_genre(self, game_name, genre_name):
        conn = None
        cursor = None
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor() 
            query = "CALL LinkGameToGenreByName(%s, %s)" # Виклик 2.b
            cursor.execute(query, (game_name, genre_name))
            conn.commit() 
            return True
        except Exception as e:
            if conn: conn.rollback() 
            print(f"Помилка при виклику LinkGameToGenreByName: {e}")
            return False
        finally:
            if cursor: cursor.close()
            if conn: conn.close()

    def call_show_price_stats(self, stat_type):
        conn = None
        cursor = None
        result = None
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor(dictionary=True) 
            query = "CALL ShowGamePriceStats(%s)" # Виклик 2.d
            cursor.execute(query, (stat_type,))
            result = cursor.fetchone()
        except Exception as e:
            print(f"Помилка при виклику ShowGamePriceStats: {e}")
        finally:
            if cursor: cursor.close()
            if conn: conn.close()
        return result
    