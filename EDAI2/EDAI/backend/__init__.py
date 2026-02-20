from flask import Flask
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room, leave_room
from config import Config
from database import init_db

socketio = SocketIO(cors_allowed_origins="*")

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Enable CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # Initialize database
    init_db(app)
    
    # Initialize SocketIO
    socketio.init_app(app)
    
    # Register blueprints
    from routes import api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    return app

# WebRTC Signaling handlers
@socketio.on('join-room')
def handle_join_room(data):
    room_id = data.get('roomId')
    join_room(room_id)
    emit('user-joined', {'userId': request.sid}, room=room_id, skip_sid=request.sid)
    print(f"User {request.sid} joined room {room_id}")

@socketio.on('offer')
def handle_offer(data):
    room_id = data.get('roomId')
    offer = data.get('offer')
    emit('offer', {'offer': offer, 'userId': request.sid}, room=room_id, skip_sid=request.sid)

@socketio.on('answer')
def handle_answer(data):
    room_id = data.get('roomId')
    answer = data.get('answer')
    emit('answer', {'answer': answer, 'userId': request.sid}, room=room_id, skip_sid=request.sid)

@socketio.on('ice-candidate')
def handle_ice_candidate(data):
    room_id = data.get('roomId')
    candidate = data.get('candidate')
    emit('ice-candidate', {'candidate': candidate, 'userId': request.sid}, room=room_id, skip_sid=request.sid)

@socketio.on('leave-room')
def handle_leave_room(data):
    room_id = data.get('roomId')
    leave_room(room_id)
    emit('user-left', {'userId': request.sid}, room=room_id)
    print(f"User {request.sid} left room {room_id}")

if __name__ == '__main__':
    from flask import request
    app = create_app()
    # Use port 5050 to avoid conflicts with macOS AirPlay / other services
    socketio.run(app, debug=True, host='0.0.0.0', port=5050, allow_unsafe_werkzeug=True)


