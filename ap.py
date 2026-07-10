from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import json
import os

LEADERBOARD_FILE = 'leaderboard.json'
MAX_ENTRIES = 10

app = Flask(__name__, static_folder='.')
CORS(app)


def load_leaderboard():
    if not os.path.exists(LEADERBOARD_FILE):
        return []
    try:
        with open(LEADERBOARD_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return []


def save_leaderboard(lb):
    with open(LEADERBOARD_FILE, 'w', encoding='utf-8') as f:
        json.dump(lb, f, ensure_ascii=False, indent=2)


@app.route('/')
def index():
    return send_from_directory('.', 'index.html')


@app.route('/leaderboard', methods=['GET'])
def get_leaderboard():
    lb = load_leaderboard()
    return jsonify(lb)


@app.route('/score', methods=['POST'])
def post_score():
    data = request.get_json(force=True, silent=True) or {}
    name = data.get('name', 'Anonymous')
    try:
        score = int(data.get('score', 0))
    except Exception:
        score = 0

    name = str(name)[:50]

    lb = load_leaderboard()
    lb.append({
        'name': name,
        'score': score
    })
    lb = sorted(lb, key=lambda x: x.get('score', 0), reverse=True)[:MAX_ENTRIES]
    save_leaderboard(lb)
    return jsonify({'status': 'ok', 'leaderboard': lb})


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
