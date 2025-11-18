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


if __name__ == '__main__':
    app.run(debug=True, port=5000)
    