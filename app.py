from flask import Flask, jsonify, request
from services.game_service import GameService 
app = Flask(__name__) 
game_service = GameService()
@app.route('/api/games', methods=['GET'])
def get_all_games():
    games = game_service.get_all_games() 
    return jsonify(games), 200
@app.route('/api/games', methods=['POST'])
def create_new_game():
    game_data = request.json 
    
    if not game_data or not all(key in game_data for key in ['name_game', 'date_of_issue', 'price', 'Publishers_idPublishers']):
        return jsonify({"message": "Необхідно надати повні дані гри."}), 400
    new_id = game_service.create_game(game_data)
    
    if new_id:
        return jsonify({"message": "Гра успішно створена.", "idGames": new_id}), 201 
    else:
        return jsonify({"message": "Помилка сервера при створенні гри. Перевірте лог."}), 500
@app.route('/api/games/<int:game_id>', methods=['PUT'])
def update_existing_game(game_id):
    game_data = request.json
    
    if not game_data:
        return jsonify({"message": "Необхідно надати дані для оновлення."}), 400
        
    rows_affected = game_service.update_game(game_id, game_data)
    
    if rows_affected > 0:
        return jsonify({"message": f"Гра з ID {game_id} успішно оновлена."}), 200
    else:
        return jsonify({"message": f"Гра з ID {game_id} не знайдена або дані не змінились."}), 404
@app.route('/api/games/<int:game_id>', methods=['DELETE'])
def delete_existing_game(game_id):
    rows_affected = game_service.delete_game(game_id)
    
    if rows_affected > 0:
        return jsonify({"message": f"Гра з ID {game_id} успішно видалена."}), 200
    else:
        return jsonify({"message": f"Гра з ID {game_id} не знайдена."}), 404
@app.route('/api/publishers/<int:publisher_id>/games', methods=['GET'])
def get_publisher_games_route(publisher_id):
    games = game_service.get_publisher_games(publisher_id)
    
    if games:
        publisher_name = games[0]['publisher_name']
        return jsonify({
            "publisher": publisher_name,
            "games": [
                {"name": g['name_game'], "date": g['date_of_issue'], "price": g['price']} 
                for g in games
            ]
        }), 200
    else:
        return jsonify({"message": f"Видавець з ID {publisher_id} не знайдений, або він не має ігор."}), 404
@app.route('/api/games/<int:game_id>/genres', methods=['GET'])
def get_game_genres_route(game_id):
    result = game_service.get_game_genres(game_id)
    
    if result:
        return jsonify({
            "game": result['name_game'],
            "genres": result['genres_list'].split(', ')
        }), 200
    else:
        return jsonify({"message": f"Гра з ID {game_id} не знайдена, або не має жанрів."}), 404

# --- НОВІ КОНТРОЛЕРИ ДЛЯ ЗБЕРЕЖУВАНИХ ПРОЦЕДУР ---

@app.route('/api/comments', methods=['POST'])
def add_new_comment_sp():
    """Виклик процедури 2.a: InsertNewComment (з тригером 1.1)."""
    data = request.json
    game_id = data.get('Games_idGames')
    comment_text = data.get('comment_text')

    if not all([game_id, comment_text]):
        return jsonify({"message": "Необхідно надати Games_idGames та comment_text."}), 400

    success = game_service.add_comment(game_id, comment_text)

    if success:
        return jsonify({"message": "Коментар успішно додано."}), 201
    else:
        # У разі помилки (наприклад, неіснуючий Games_idGames)
        return jsonify({"message": "Помилка при додаванні коментаря. Перевірте ID гри або лог."}), 500

@app.route('/api/game_genre_link', methods=['POST'])
def link_game_to_genre_sp():
    """Виклик процедури 2.b: LinkGameToGenreByName (M:M)."""
    data = request.json
    game_name = data.get('game_name')
    genre_name = data.get('genre_name')

    if not all([game_name, genre_name]):
        return jsonify({"message": "Необхідно надати game_name та genre_name."}), 400

    success = game_service.link_game_genre(game_name, genre_name)

    if success:
        return jsonify({"message": f"Гра '{game_name}' успішно пов'язана з жанром '{genre_name}'."}), 200
    else:
        return jsonify({"message": "Помилка при зв'язуванні. Перевірте назви гри/жанру або лог."}), 500

@app.route('/api/games/stats/<string:stat_type>', methods=['GET'])
def get_game_price_stats_sp(stat_type):
    """Виклик процедури 2.d: ShowGamePriceStats (з UDF)."""
    valid_types = ['MAX', 'MIN', 'SUM', 'AVG']
    stat_type = stat_type.upper()
    
    if stat_type not in valid_types:
        return jsonify({"message": f"Недійсний тип статистики. Дозволено: {', '.join(valid_types)}"}), 400

    result = game_service.get_price_stats(stat_type)
    
    if result and result['Result'] is not None:
        return jsonify({
            "statistic": result['Statistic_Type'],
            "value": result['Result']
        }), 200
    else:
        return jsonify({"message": "Помилка при отриманні статистики або дані відсутні."}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
    