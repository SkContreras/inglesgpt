from flask import Blueprint, request, jsonify, send_file
import openai
from modules.openai_utils import get_response_content
import os
import io
import yaml

bp = Blueprint('listening', __name__)

# Load prompts from YAML
prompts_path = os.path.join(os.path.dirname(__file__), '..', '..', 'backend', 'prompts', 'listening.yml')
with open(prompts_path, 'r', encoding='utf-8') as f:
    prompts = yaml.safe_load(f)

@bp.route('/generate_audio', methods=['POST'])
def generate_audio():
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    data = request.get_json()
    text = data.get('text')
    voice = data.get('voice', 'alloy')  # alloy, echo, fable, onyx, nova, shimmer

    if not text:
        return jsonify({'error': 'Text is required'}), 400

    try:
        response = client.audio.speech.create(
            model="tts-1",
            voice=voice,
            input=text
        )
        # Since it's streaming, need to handle as bytes
        audio_bytes = io.BytesIO()
        for chunk in response.iter_bytes():
            audio_bytes.write(chunk)
        audio_bytes.seek(0)
        return send_file(audio_bytes, mimetype='audio/mpeg')
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/get_listening_exercise', methods=['GET'])
def get_listening_exercise():
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    level = request.args.get('level', 'intermediate')
    # Generate a dialogue or story using AI
    prompt = prompts['generate_listening_exercise']['user'].format(level=level)

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300
        )
        exercise = get_response_content(response)
        return jsonify({'exercise': exercise})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/submit_answers', methods=['POST'])
def submit_answers():
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    data = request.get_json()
    answers = data.get('answers')
    # Evaluate answers using AI
    return jsonify({'feedback': 'Good job!'})  # Mock
