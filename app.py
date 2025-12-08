from flask import Flask, jsonify
from repository import TrailRepository

app = Flask(__name__)
repo = TrailRepository()

@app.route('/')
def home():
    return "TrailService API is Running!"

# GET all trails
@app.route('/api/trails', methods=['GET'])
def get_trails():
    try:
        data = repo.get_all_trails()
        return jsonify(data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# GET single trail by ID
@app.route('/api/trails/<int:trail_id>', methods=['GET'])
def get_trail(trail_id):
    try:
        data = repo.get_trail_by_id(trail_id)
        if data:
            return jsonify(data), 200
        else:
            return jsonify({'message': 'Trail not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)