from flask import Blueprint, request, jsonify
from modules.ai_core.ai_core import evaluate_text
from modules.openai_utils import get_response_content
import yaml
import openai
import os

bp = Blueprint('writing', __name__)

# Load prompts from YAML
import os
prompts_path = os.path.join(os.path.dirname(__file__), '..', '..', 'backend', 'prompts', 'writing.yml')
with open(prompts_path, 'r', encoding='utf-8') as f:
    prompts = yaml.safe_load(f)

@bp.route('/submit_text', methods=['POST'])
def submit_text():
    data = request.get_json()
    text = data.get('text')
    level = data.get('level', 'intermediate')
    user_id = data.get('user_id')

    if not text:
        return jsonify({'error': 'Text is required'}), 400

    # Use AI core to evaluate
    evaluation_data = {'text': text, 'level': level}
    # Since evaluate_text is a function, but to call it, better to import and call directly, but since it's a route, perhaps make it a utility.

    # For simplicity, duplicate the logic here or make evaluate_text a utility function.

    # For now, assume we call the route, but since it's internal, better to extract the logic.

    # To keep modular, let's make evaluate_text a utility.

    # But for now, inline it.

    import openai
    import os

    openai.api_key = os.getenv('OPENAI_API_KEY')

    prompt = prompts['evaluate_text']['user'].format(level=level, text=text)

    try:
        response = openai.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "system", "content": prompts['evaluate_text']['system']}, {"role": "user", "content": prompt}],
            max_tokens=300
        )
        evaluation = get_response_content(response)
        # Save to database if needed
        return jsonify({'evaluation': evaluation, 'score': 7})  # Mock score
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/get_exercises', methods=['GET'])
def get_exercises():
    # Generate writing exercises
    # Similar to ai_core
    return jsonify({'exercises': ['Write a paragraph about your daily routine.']})
