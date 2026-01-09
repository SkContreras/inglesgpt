from flask import Blueprint, request, jsonify
import openai
from modules.openai_utils import get_response_content
import os
import yaml

bp = Blueprint('speaking', __name__)

# Load prompts from YAML
prompts_path = os.path.join(os.path.dirname(__file__), '..', '..', 'backend', 'prompts', 'speaking.yml')
with open(prompts_path, 'r', encoding='utf-8') as f:
    prompts = yaml.safe_load(f)

@bp.route('/transcribe_audio', methods=['POST'])
def transcribe_audio():
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400

    audio_file = request.files['audio']
    audio_bytes = audio_file.read()

    try:
        transcription = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_bytes,
            response_format="text"
        )
        return jsonify({'transcription': transcription})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/evaluate_speech', methods=['POST'])
def evaluate_speech():
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    data = request.get_json()
    transcription = data.get('transcription')
    expected = data.get('expected', '')
    level = data.get('level', 'intermediate')

    # Evaluate using AI
    prompt = prompts['evaluate_speech']['user'].format(transcription=transcription, expected=expected, level=level)

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200
        )
        feedback = get_response_content(response)
        return jsonify({'feedback': feedback})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


