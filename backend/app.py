from flask import Flask, request, jsonify
from flask_cors import CORS
import pymysql

app = Flask(__name__)
CORS(app)

DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "",
    "database": "hexa_defense_simple",
    "cursorclass": pymysql.cursors.DictCursor,
    "charset": "utf8mb4"
}

def get_connection():
    return pymysql.connect(**DB_CONFIG)

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "ok": True,
        "message": "Simple Hexa Defense API is running"
    }), 200

@app.route("/api/progress/save", methods=["POST"])
def save_progress():
    data = request.get_json(silent=True) or {}

    player_name = (data.get("player_name") or "").strip()
    level_number = int(data.get("level_number", 1))
    wave_number = int(data.get("wave_number", 1))
    score = int(data.get("score", 0))

    if not player_name:
        return jsonify({
            "ok": False,
            "error": "player_name is required"
        }), 400

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            sql = """
                INSERT INTO game_progress (player_name, level_number, wave_number, score)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    level_number = VALUES(level_number),
                    wave_number = VALUES(wave_number),
                    score = VALUES(score)
            """
            cursor.execute(sql, (player_name, level_number, wave_number, score))
        connection.commit()

        return jsonify({
            "ok": True,
            "message": "progress saved",
            "data": {
                "player_name": player_name,
                "level_number": level_number,
                "wave_number": wave_number,
                "score": score
            }
        }), 200

    finally:
        connection.close()

@app.route("/api/progress/load", methods=["GET"])
def load_progress():
    player_name = (request.args.get("player_name") or "").strip()

    if not player_name:
        return jsonify({
            "ok": False,
            "error": "player_name is required"
        }), 400

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            sql = """
                SELECT player_name, level_number, wave_number, score, updated_at
                FROM game_progress
                WHERE player_name = %s
            """
            cursor.execute(sql, (player_name,))
            row = cursor.fetchone()

        if row is None:
            return jsonify({
                "ok": False,
                "error": "progress not found"
            }), 404

        return jsonify({
            "ok": True,
            "data": row
        }), 200

    finally:
        connection.close()

if __name__ == "__main__":
    app.run(debug=True, port=5001)