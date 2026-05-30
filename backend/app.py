import os
from flask import Flask
from flask_cors import CORS
from models import db
from routes.auth import auth_bp
from routes.chat import chat_bp
from routes.mood import mood_bp
from dotenv import load_dotenv

load_dotenv()

def create_app():
    app = Flask(__name__)
    # Allow credentials and specific origins if needed, here we allow all for local dev
    CORS(app, supports_credentials=True, resources={r"/api/*": {"origins": "*"}})
    
    # Configure SQLite Database
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'chitraksha.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    
    # Register Blueprints
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(chat_bp, url_prefix='/api/chat')
    app.register_blueprint(mood_bp, url_prefix='/api/mood')
    
    with app.app_context():
        db.create_all()
        
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5001, debug=True)
