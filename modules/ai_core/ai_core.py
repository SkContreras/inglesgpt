from flask import Blueprint, request, jsonify
import openai
import os
from typing import Any, cast
from openai.types.chat import ChatCompletionMessageParam
import yaml

bp = Blueprint('ai_core', __name__)

# Load prompts from YAML
import os
prompts_path = os.path.join(os.path.dirname(__file__), '..', '..', 'backend', 'prompts', 'ai_core.yml')
with open(prompts_path, 'r', encoding='utf-8') as f:
    prompts = yaml.safe_load(f)

SYSTEM_PROMPT = prompts['system_prompt']


def _get_response_content(response: Any) -> str:
    """Extracts the text content safely from different response shapes.
    Returns an empty string when content is missing or None.
    """
    try:
        if not response:
            return ""

        # responses can be dict-like or objects with attributes
        choices = getattr(response, 'choices', None) or (response.get('choices') if isinstance(response, dict) else None)
        if not choices:
            return ""

        first = choices[0]

        # message can be a dict or an object
        content = None
        if isinstance(first, dict):
            msg = first.get('message')
            if isinstance(msg, dict):
                content = msg.get('content') or msg.get('text')
            else:
                content = first.get('text') or first.get('content')
        else:
            msg = getattr(first, 'message', None)
            if msg is not None:
                content = getattr(msg, 'content', None) or getattr(msg, 'text', None)
            else:
                content = getattr(first, 'text', None) or getattr(first, 'content', None)

        if content is None:
            return ""

        return str(content).strip()
    except Exception:
        return ""


def _get_openai_client():
    """Try to return a new OpenAI client; if that fails, set module-level api key and use legacy calls.
    Returns the client or None when fallback should be used.
    """
    try:
        return openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    except Exception:
        openai.api_key = os.getenv('OPENAI_API_KEY')
        return None


@bp.route('/generate_response', methods=['POST'])
def generate_response():
    from backend.models import User, UserProfile, Message, db

    client = _get_openai_client()
    data = request.get_json()
    user_message = data.get('message')
    user_id = data.get('user_id')  # Add user_id parameter
    level = data.get('level', 'intermediate')
    context = data.get('context', '')
    context_type = data.get('context_type', 'general_chat')
    session_id = data.get('session_id')

    # Check if user has completed onboarding
    onboarding_completed = False
    if user_id:
        try:
            user = User.query.get(user_id)
            if user and user.profile and user.profile.learning_style is not None:
                onboarding_completed = True
        except:
            pass

    # If onboarding not completed, start it automatically
    if not onboarding_completed:
        # Start onboarding process
        try:
            from modules.onboarding.onboarding import StudentProfiler
            profiler = StudentProfiler()

            # Begin with motivation question
            first_question = {
                "step": 1,
                "type": "motivation",
                "question": "¿Por qué quieres aprender inglés? (puedes elegir más de una opción)",
                "options": [
                    "Para mi trabajo o carrera profesional",
                    "Para jugar videojuegos en inglés",
                    "Para viajar y conocer nuevos lugares",
                    "Para hablar con mi pareja o amigos",
                    "Por motivos académicos o de estudio",
                    "Otro motivo (cuéntame)"
                ],
                "instruction": "Elige la opción que más se parezca a tu situación, o cuéntame tu razón personal."
            }

            return jsonify({
                'response': "¡Hola! Soy Roxy, tu tutora de inglés. Vamos a conocernos un poco para crear el mejor plan de aprendizaje para ti.",
                'start_onboarding': True,
                'current_question': first_question,
                'onboarding_phase': 'interview'
            })
        except Exception as e:
            # Fallback if onboarding fails
            pass

    # Normal conversation flow with memory
    try:
        # Store user message
        if user_id:
            user_msg = Message(
                user_id=user_id,
                role='user',
                content=user_message,
                session_id=session_id,
                context_type=context_type
            )
            db.session.add(user_msg)
            db.session.commit()

        # Load conversation history (last 20 messages for context)
        conversation_messages = []
        if user_id:
            recent_messages = Message.query.filter_by(user_id=user_id).order_by(Message.timestamp.desc()).limit(20).all()
            # Reverse to get chronological order
            recent_messages.reverse()

            for msg in recent_messages:
                conversation_messages.append({
                    "role": msg.role,
                    "content": msg.content
                })

        # Add current user message if not already in history
        if not conversation_messages or conversation_messages[-1]["content"] != user_message:
            conversation_messages.append({"role": "user", "content": user_message})

        # Prepare messages for OpenAI
        system_message = {"role": "system", "content": f"{SYSTEM_PROMPT}\nUser level: {level}\nContext: {context}"}
        messages = cast(list[ChatCompletionMessageParam], [system_message] + conversation_messages[-19:])  # Keep last 19 + system

        # Generate response
        if client is not None:
            response = client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
        else:
            response = openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )

        ai_response = _get_response_content(response)

        # Store AI response
        if user_id:
            ai_msg = Message(
                user_id=user_id,
                role='assistant',
                content=ai_response,
                session_id=session_id,
                context_type=context_type
            )
            db.session.add(ai_msg)
            db.session.commit()

        return jsonify({'response': ai_response})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/evaluate_text', methods=['POST'])
def evaluate_text():
    client = _get_openai_client()
    data = request.get_json()
    text = data.get('text')
    level = data.get('level', 'intermediate')

    prompt = prompts['evaluate_text']['user'].format(level=level, text=text)

    try:
        messages = cast(list[ChatCompletionMessageParam], [{"role": "system", "content": prompts['evaluate_text']['system']}, {"role": "user", "content": prompt}])
        if client is not None:
            response = client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                max_tokens=300
            )
        else:
            response = openai.chat.completions.create(
                model="gpt-4",
                messages=messages,
                max_tokens=300
            )
        evaluation = _get_response_content(response)
        return jsonify({'evaluation': evaluation})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/generate_exercise', methods=['POST'])
def generate_exercise():
    client = _get_openai_client()
    data = request.get_json()
    topic = data.get('topic', 'grammar')
    level = data.get('level', 'intermediate')

    prompt = prompts['generate_exercise']['user'].format(topic=topic, level=level)

    try:
        messages = cast(list[ChatCompletionMessageParam], [{"role": "system", "content": prompts['generate_exercise']['system']}, {"role": "user", "content": prompt}])
        if client is not None:
            response = client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                max_tokens=300
            )
        else:
            response = openai.chat.completions.create(
                model="gpt-4",
                messages=messages,
                max_tokens=300
            )
        exercise = _get_response_content(response)
        return jsonify({'exercise': exercise})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/get_chat_history/<int:user_id>', methods=['GET'])
def get_chat_history(user_id):
    """Retrieve chat history for a user"""
    try:
        from backend.models import Message

        # Get query parameters
        limit = int(request.args.get('limit', 50))
        context_type = request.args.get('context_type')

        # Build query
        query = Message.query.filter_by(user_id=user_id)
        if context_type:
            query = query.filter_by(context_type=context_type)

        # Get messages
        messages = query.order_by(Message.timestamp.asc()).limit(limit).all()

        # Format for frontend
        chat_history = []
        for msg in messages:
            chat_history.append({
                'id': msg.id,
                'role': msg.role,
                'content': msg.content,
                'timestamp': msg.timestamp.isoformat(),
                'session_id': msg.session_id,
                'context_type': msg.context_type
            })

        return jsonify({'chat_history': chat_history})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
