from flask import Blueprint, request, jsonify
from models import db, MoodEntry
from routes.chat import token_required

mood_bp = Blueprint('mood', __name__)

@mood_bp.route('/', methods=['POST'])
@token_required
def log_mood(current_user):
    data = request.json
    if not data or 'mood_score' not in data:
        return jsonify({'error': 'mood_score is required'}), 400
        
    try:
        score = int(data['mood_score'])
        if score < 1 or score > 5:
            raise ValueError()
    except ValueError:
        return jsonify({'error': 'mood_score must be an integer between 1 and 5'}), 400

    mood = MoodEntry(user_id=current_user.id, mood_score=score)
    db.session.add(mood)
    db.session.commit()
    
    return jsonify({'message': 'Mood logged successfully'}), 201

@mood_bp.route('/', methods=['GET'])
@token_required
def get_moods(current_user):
    moods = MoodEntry.query.filter_by(user_id=current_user.id).order_by(MoodEntry.timestamp.desc()).limit(100).all()
    # Return chronologically
    moods.reverse()
    return jsonify([{'score': m.mood_score, 'timestamp': m.timestamp.isoformat()} for m in moods]), 200
