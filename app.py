from flask import Flask, jsonify, request
from flasgger import Swagger
from repository import TrailRepository

app = Flask(__name__)
# Initialize Swagger
swagger = Swagger(app) 

# Initialize Repository
repo = TrailRepository()

@app.route('/')
def home():
    return "TrailService API is Running!"

# ==========================================
# 1. APP_USER ROUTES
# ==========================================
@app.route('/api/users', methods=['POST'])
def create_user():
    """
    Create a new App User
    ---
    tags:
      - APP_USER
    parameters:
      - name: body
        in: body
        required: true
        schema:
          id: AppUser
          required:
            - OwnerName
            - OwnerEmail
          properties:
            OwnerID:
              type: integer
              readOnly: true
            OwnerName:
              type: string
            OwnerEmail:
              type: string
    responses:
      201:
        description: User created successfully
    """
    # NOTE: Add repo.add_user() later
    return jsonify({'message': 'User created (Mock)'}), 201

# ==========================================
# 2. TRAIL ROUTES
# ==========================================
@app.route('/api/trails', methods=['GET'])
def get_trails():
    """
    Get all trails
    ---
    tags:
      - TRAIL
    responses:
      200:
        description: A list of trails
        schema:
          type: array
          items:
            $ref: '#/definitions/Trail'
    """
    try:
        data = repo.get_all_trails()
        return jsonify(data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/trails', methods=['POST'])
def create_trail():
    """
    Create a new trail
    ---
    tags:
      - TRAIL
    parameters:
      - name: body
        in: body
        required: true
        schema:
          id: Trail
          required:
            - OwnerID
            - TrailName
          properties:
            TrailID:
              type: integer
              readOnly: true
            OwnerID:
              type: integer
            TrailName:
              type: string
            Difficulty:
              type: string
            Distance:
              type: number
              format: float
            ElevationGain:
              type: integer
            EstTime:
              type: string
            RouteType:
              type: string
    responses:
      201:
        description: Trail created successfully
    """
    try:
        data = request.json
        if not data or 'OwnerID' not in data or 'TrailName' not in data:
            return jsonify({'error': 'Missing required fields'}), 400
        
        new_id = repo.add_trail(data)
        return jsonify({'message': 'Trail created', 'TrailID': new_id}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/trails/<int:trail_id>', methods=['GET'])
def get_trail(trail_id):
    """
    Get a specific trail by ID
    ---
    tags:
      - TRAIL
    parameters:
      - name: trail_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Trail details found
        schema:
          $ref: '#/definitions/Trail'
      404:
        description: Trail not found
    """
    try:
        data = repo.get_trail_by_id(trail_id)
        if data:
            return jsonify(data), 200
        else:
            return jsonify({'message': 'Trail not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/trails/<int:trail_id>', methods=['PUT'])
def update_trail(trail_id):
    """
    Update a trail
    ---
    tags:
      - TRAIL
    parameters:
      - name: trail_id
        in: path
        type: integer
        required: true
      - name: body
        in: body
        required: true
        schema:
          id: TrailUpdate
          properties:
            TrailName:
              type: string
            Difficulty:
              type: string
            Distance:
              type: number
            ElevationGain:
              type: integer
            EstTime:
              type: string
            RouteType:
              type: string
    responses:
      200:
        description: Trail updated successfully
    """
    try:
        data = request.json
        repo.update_trail(trail_id, data)
        return jsonify({'message': 'Trail updated successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/trails/<int:trail_id>', methods=['DELETE'])
def delete_trail(trail_id):
    """
    Delete a trail
    ---
    tags:
      - TRAIL
    parameters:
      - name: trail_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Trail deleted successfully
    """
    try:
        repo.delete_trail(trail_id)
        return jsonify({'message': 'Trail deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/waypoints', methods=['POST'])
def create_waypoint():
    """
    Add a Waypoint to a trail
    ---
    tags:
      - WAYPOINT
    parameters:
      - name: body
        in: body
        required: true
        schema:
          id: Waypoint
          required:
            - TrailID
            - SequenceNum
            - Latitude
            - Longitude
          properties:
            TrailID:
              type: integer
            SequenceNum:
              type: integer
            Latitude:
              type: number
              format: float
            Longitude:
              type: number
              format: float
    responses:
      201:
        description: Waypoint added successfully
    """
    return jsonify({'message': 'Waypoint added (Mock)'}), 201

# ==========================================
# 4. TRAIL_LOG ROUTES
# ==========================================
@app.route('/api/logs', methods=['POST'])
def create_log():
    """
    Create a Trail Log entry
    ---
    tags:
      - TRAIL_LOG
    parameters:
      - name: body
        in: body
        required: true
        schema:
          id: TrailLog
          required:
            - TrailID
            - OwnerID
            - Action
          properties:
            LogID:
              type: integer
              readOnly: true
            TrailID:
              type: integer
            OwnerID:
              type: integer
            Action:
              type: string
            LogTimestamp:
              type: string
              format: date-time
    responses:
      201:
        description: Log entry created successfully
    """
    return jsonify({'message': 'Log created (Mock)'}), 201

# ==========================================
# 5. ACTIVITY ROUTES (CONNECTED TO DB)
# ==========================================
@app.route('/api/activities', methods=['GET', 'POST'])
def handle_activities():
    """
    Get all activities or Create a new one
    ---
    tags:
      - ACTIVITY
    parameters:
      - name: body
        in: body
        required: false
        schema:
          id: Activity
          required:
            - ActivityName
          properties:
            ActivityName:
              type: string
    responses:
      200:
        description: List of activities or Created successfully
    """
    try:
        if request.method == 'GET':
            return jsonify(repo.get_all_activities()), 200
            
        if request.method == 'POST':
            data = request.json
            if not data or 'ActivityName' not in data:
                return jsonify({'error': 'Missing ActivityName'}), 400
            
            repo.add_activity(data['ActivityName'])
            return jsonify({'message': 'Activity created successfully'}), 201
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==========================================
# 6. TRAIL_ACTIVITY ROUTES (CONNECTED TO DB)
# ==========================================
@app.route('/api/trail_activities', methods=['POST'])
def assign_activity():
    """
    Assign an Activity to a Trail
    ---
    tags:
      - TRAIL_ACTIVITY
    parameters:
      - name: body
        in: body
        required: true
        schema:
          id: TrailActivity
          required:
            - ActivityID
            - TrailID
          properties:
            ActivityID:
              type: integer
            TrailID:
              type: integer
    responses:
      201:
        description: Activity assigned to trail successfully
    """
    try:
        data = request.json
        if not data or 'TrailID' not in data or 'ActivityID' not in data:
            return jsonify({'error': 'Missing TrailID or ActivityID'}), 400

        repo.add_trail_activity(data['TrailID'], data['ActivityID'])
        return jsonify({'message': 'Activity successfully assigned to Trail'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)