from flask import Blueprint, request, jsonify, Response, stream_with_context
from models import db, ChatSession, ChatMessage, User
from services.llm import generate_chat_stream
import jwt
import os
from functools import wraps

chat_bp = Blueprint('chat', __name__)
JWT_SECRET = os.getenv('JWT_SECRET', 'chitraksha-super-secret-key-2026')

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        try:
            token = token.split(" ")[1] # Bearer token
            data = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
            current_user = User.query.get(data['user_id'])
        except Exception as e:
            return jsonify({'message': 'Token is invalid!'}), 401
        return f(current_user, *args, **kwargs)
    return decorated

@chat_bp.route('/sessions', methods=['GET', 'POST'])
@token_required
def manage_sessions(current_user):
    if request.method == 'POST':
        new_session = ChatSession(user_id=current_user.id)
        db.session.add(new_session)
        db.session.commit()
        return jsonify({'session_id': new_session.id}), 201
    
    sessions = ChatSession.query.filter_by(user_id=current_user.id).order_by(ChatSession.created_at.desc()).all()
    return jsonify([{'id': s.id, 'created_at': s.created_at.isoformat()} for s in sessions]), 200

@chat_bp.route('/sessions/<int:session_id>/messages', methods=['GET'])
@token_required
def get_messages(current_user, session_id):
    session = ChatSession.query.filter_by(id=session_id, user_id=current_user.id).first()
    if not session:
        return jsonify({'error': 'Session not found'}), 404
        
    messages = ChatMessage.query.filter_by(session_id=session.id).order_by(ChatMessage.timestamp.asc()).all()
    return jsonify([{'role': m.role, 'content': m.content, 'timestamp': m.timestamp.isoformat()} for m in messages]), 200

@chat_bp.route('/sessions/<int:session_id>/stream', methods=['POST'])
@token_required
def stream_message(current_user, session_id):
    session = ChatSession.query.filter_by(id=session_id, user_id=current_user.id).first()
    if not session:
        return jsonify({'error': 'Session not found'}), 404

    data = request.json
    user_content = data.get('content')
    
    if not user_content:
        return jsonify({'error': 'Content is required'}), 400

    # Save user message
    user_message = ChatMessage(session_id=session.id, role='user', content=user_content)
    db.session.add(user_message)
    db.session.commit()

    # Get recent context for LLM (last 10 messages)
    recent_messages = ChatMessage.query.filter_by(session_id=session.id).order_by(ChatMessage.timestamp.asc()).limit(10).all()
    msg_history = [{'role': m.role, 'content': m.content} for m in recent_messages]

    def sse_generator():
        full_response = ""
        print(f"Starting SSE generator for session {session.id}")
        for chunk_json in generate_chat_stream(msg_history, current_user.age):
            print(f"SSE yielding: {chunk_json}")
            # Pass the raw JSON string down as SSE data
            yield f"data: {chunk_json}\n\n"
            
            import json
            try:
                chunk_data = json.loads(chunk_json)
                if 'chunk' in chunk_data:
                    full_response += chunk_data['chunk']
            except:
                pass
        
        # Save assistant message to DB after stream finishes
        if full_response:
            with db.session.begin_nested():
                assistant_message = ChatMessage(session_id=session.id, role='assistant', content=full_response)
                db.session.add(assistant_message)
            db.session.commit()
            
        yield "data: [DONE]\n\n"

    return Response(stream_with_context(sse_generator()), mimetype='text/event-stream')
