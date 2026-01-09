from flask import Blueprint, request, jsonify, send_file
import openai
from modules.openai_utils import get_response_content
from typing import Any, cast
import os
import io

bp = Blueprint('conversation', __name__)

conversation_history = []  # In memory, for demo; use DB in production

@bp.route('/chat_audio', methods=['POST'])
def chat_audio():
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file'}), 400

    audio_file = request.files['audio']
    audio_bytes = audio_file.read()

    # Transcribe
    try:
        transcription = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_bytes,
            response_format="text"
        )
    except Exception as e:
        return jsonify({'error': f'Transcription failed: {str(e)}'}), 500

    # Generate response
    conversation_history.append({"role": "user", "content": transcription})
    try:
        messages = [{"role": "system", "content": "You are Roxy, an English tutor. Respond conversationally."}] + conversation_history[-10:]  # Last 10 messages
        response = client.chat.completions.create(
            model="gpt-4",
            messages=cast(Any, messages),
            max_tokens=100
        )
        ai_response = get_response_content(response)
        conversation_history.append({"role": "assistant", "content": ai_response})
    except Exception as e:
        return jsonify({'error': f'AI response failed: {str(e)}'}), 500

    # TTS
    try:
        audio_response = client.audio.speech.create(
            model="tts-1",
            voice="alloy",
            input=ai_response
        )
        audio_bytes = io.BytesIO()
        for chunk in audio_response.iter_bytes():
            audio_bytes.write(chunk)
        audio_bytes.seek(0)
        return send_file(audio_bytes, mimetype='audio/mpeg')
    except Exception as e:
        return jsonify({'error': f'TTS failed: {str(e)}'}), 500
