from flask import Flask, send_from_directory
from flask_migrate import Migrate
from flask_cors import CORS
from dotenv import load_dotenv
import os
import sys

# Ensure project root is on sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, BASE_DIR)

load_dotenv()

app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Import db and models
from backend.models import db, User, Progress, Error

db.init_app(app)
migrate = Migrate(app, db)

# Import modules
from modules.ai_core import ai_core
from modules.writing import writing
from modules.listening import listening
from modules.speaking import speaking
from modules.conversation import conversation
from modules.levels import levels
from modules.exams import exams
from modules.voice_agents import voice_agents
from modules.student_profile import student_profile
from modules.onboarding import onboarding

# Register blueprints
app.register_blueprint(ai_core.bp, url_prefix='/ai_core')
app.register_blueprint(writing.bp, url_prefix='/writing')
app.register_blueprint(listening.bp, url_prefix='/listening')
app.register_blueprint(speaking.bp, url_prefix='/speaking')
app.register_blueprint(conversation.bp, url_prefix='/conversation')
app.register_blueprint(levels.bp, url_prefix='/levels')
app.register_blueprint(exams.bp, url_prefix='/exams')
app.register_blueprint(voice_agents.bp, url_prefix='/voice_agents')
app.register_blueprint(student_profile.bp, url_prefix='/student_profile')
app.register_blueprint(onboarding.bp, url_prefix='/onboarding')

@app.route('/')
def index():
    return send_from_directory('..', 'index.html')

@app.route('/iconos/<path:filename>')
def static_files(filename):
    return send_from_directory('../iconos', filename)

if __name__ == '__main__':
    app.run(debug=True)



