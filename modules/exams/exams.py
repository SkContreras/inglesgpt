from flask import Blueprint, request, jsonify
import openai
from modules.openai_utils import get_response_content
import os
import yaml

bp = Blueprint('exams', __name__)

# Load prompts from YAML
prompts_path = os.path.join(os.path.dirname(__file__), '..', '..', 'backend', 'prompts', 'exams.yml')
with open(prompts_path, 'r', encoding='utf-8') as f:
    prompts = yaml.safe_load(f)

@bp.route('/generate_exam', methods=['POST'])
def generate_exam():
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    data = request.get_json()
    level = data.get('level', 'intermediate')
    exam_type = data.get('type', 'multiple_choice')  # multiple_choice, fill_blanks, etc.

    prompt = prompts['generate_exam']['user'].format(exam_type=exam_type, level=level)

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500
        )
        exam = get_response_content(response)
        return jsonify({'exam': exam})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/submit_exam', methods=['POST'])
def submit_exam():
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    data = request.get_json()
    answers = data.get('answers')
    correct_answers = data.get('correct_answers')

    # Auto-correct using AI
    prompt = prompts['correct_exam']['user'].format(correct_answers=correct_answers, answers=answers)

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300
        )
        correction = get_response_content(response)
        return jsonify({'correction': correction})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
