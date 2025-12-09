from dao.game_dao import GameDAO
class GameService:
    def __init__(self):
        self.game_dao = GameDAO()
    # --- READ (основний) ---
    def get_all_games(self):
        return self.game_dao.find_all()
    # --- CREATE ---
    def create_game(self, data):
        return self.game_dao.create_game(data)
    # --- UPDATE ---
    def update_game(self, game_id, game_data):
        return self.game_dao.update_game(game_id, game_data) 
        
    # --- DELETE ---
    def delete_game(self, game_id):
        return self.game_dao.delete_game(game_id)
        
    # --- M:M ЗАПИТ ---
    def get_game_genres(self, game_id):
        """Service для отримання жанрів гри."""
        return self.game_dao.get_game_genres(game_id) 
        
    # --- M:1 ЗАПИТ ---
    def get_publisher_games(self, publisher_id):
        """Service для отримання ігор видавця."""
        return self.game_dao.get_publisher_games(publisher_id)
    
    # --- ВИКЛИКИ ПРОЦЕДУР ---
    def add_comment(self, game_id, comment_text):
        return self.game_dao.call_insert_new_comment(game_id, comment_text)

    def link_game_genre(self, game_name, genre_name):
        return self.game_dao.call_link_game_to_genre(game_name, genre_name)

    def get_price_stats(self, stat_type):
        return self.game_dao.call_show_price_stats(stat_type)
    