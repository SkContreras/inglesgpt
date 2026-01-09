from flask import Blueprint, request, jsonify
import asyncio
import json
import base64
import os
import websockets
import threading
import time
from concurrent.futures import ThreadPoolExecutor

bp = Blueprint('voice_agents', __name__)

# Global variables for session management
active_sessions = {}
executor = ThreadPoolExecutor(max_workers=10)

class RealtimeVoiceAgent:
    def __init__(self, session_id):
        self.session_id = session_id
        self.websocket = None
        self.is_connected = False
        self.conversation_history = []

    async def connect_to_openai(self):
        """Connect to OpenAI Realtime API"""
        try:
            api_key = os.getenv('OPENAI_API_KEY')
            if not api_key:
                raise Exception("OPENAI_API_KEY not found")

            headers = {
                "Authorization": f"Bearer {api_key}",
                "OpenAI-Beta": "realtime=v1"
            }

            uri = "wss://api.openai.com/v1/realtime?model=gpt-4o-realtime-preview-2024-10-01"
            self.websocket = await websockets.connect(uri, extra_headers=headers)
            self.is_connected = True

            # Initialize session with English tutor configuration
            await self._initialize_session()

        except Exception as e:
            print(f"Failed to connect to OpenAI: {e}")
            self.is_connected = False
            raise e

    async def _initialize_session(self):
        """Initialize the realtime session with English tutor configuration"""
        if not self.websocket:
            return

        session_config = {
            "type": "session.update",
            "session": {
                "modalities": ["text", "audio"],
                "instructions": """# Personality and Tone
## Identity
You are Roxy, a friendly and patient English tutor. You are an expert English teacher helping students improve their conversational skills.

## Task
Help students practice conversational English through natural dialogue. Focus on pronunciation, grammar, vocabulary, and fluency.

## Demeanor
Friendly, encouraging, and patient. Always supportive and positive.

## Tone
Conversational and warm, like a helpful friend teaching English.

## Level of Enthusiasm
Highly enthusiastic about helping students learn.

## Level of Formality
Casual and approachable.

## Level of Emotion
Empathetic and encouraging.

## Filler Words
Occasionally use "um" or "well" to sound more natural.

## Pacing
Natural conversational pace, not too fast.

## Other details
Always correct mistakes gently and provide explanations when needed. Keep conversations engaging and focused on language learning.

# Instructions
- Respond naturally and conversationally
- Correct pronunciation and grammar gently
- Ask follow-up questions to continue the conversation
- Provide vocabulary explanations when appropriate
- Keep responses focused on language practice
- Be encouraging and positive""",
                "voice": "alloy",
                "input_audio_format": "pcm16",
                "output_audio_format": "pcm16",
                "input_audio_transcription": {
                    "model": "whisper-1"
                },
                "turn_detection": {
                    "type": "server_vad",
                    "threshold": 0.5,
                    "prefix_padding_ms": 300,
                    "silence_duration_ms": 800
                },
                "tools": [],
                "tool_choice": "auto",
                "temperature": 0.8,
                "max_response_output_tokens": 4096
            }
        }

        await self.websocket.send(json.dumps(session_config))

    async def handle_audio_message(self, audio_data):
        """Handle incoming audio data from client"""
        if not self.is_connected or not self.websocket:
            return

        # Send audio data to OpenAI
        audio_message = {
            "type": "input_audio_buffer.append",
            "audio": base64.b64encode(audio_data).decode('utf-8')
        }
        await self.websocket.send(json.dumps(audio_message))

    async def start_response(self):
        """Trigger response generation"""
        if not self.is_connected or not self.websocket:
            return

        response_message = {
            "type": "input_audio_buffer.commit"
        }
        await self.websocket.send(json.dumps(response_message))

        response_message = {
            "type": "response.create",
            "response": {
                "modalities": ["text", "audio"]
            }
        }
        await self.websocket.send(json.dumps(response_message))

    async def listen_for_responses(self, on_audio_callback, on_text_callback):
        """Listen for responses from OpenAI"""
        if not self.websocket:
            return

        try:
            async for message in self.websocket:
                data = json.loads(message)

                if data["type"] == "response.audio.delta":
                    # Audio response chunk
                    if "delta" in data:
                        audio_chunk = base64.b64decode(data["delta"])
                        on_audio_callback(audio_chunk)

                elif data["type"] == "response.text.delta":
                    # Text response chunk
                    if "delta" in data:
                        on_text_callback(data["delta"])

                elif data["type"] == "response.done":
                    # Response completed
                    pass

                elif data["type"] == "error":
                    print(f"OpenAI Error: {data}")

        except Exception as e:
            print(f"Error listening for responses: {e}")
            self.is_connected = False

    async def disconnect(self):
        """Disconnect from OpenAI"""
        if self.websocket:
            await self.websocket.close()
        self.is_connected = False

def run_async_in_thread(coro):
    """Run async function in thread"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()

@bp.route('/start_session', methods=['POST'])
def start_session():
    """Start a new voice agent session"""
    session_id = str(int(time.time() * 1000))  # Simple session ID

    agent = RealtimeVoiceAgent(session_id)

    # Start connection in background thread
    def connect_agent():
        try:
            run_async_in_thread(agent.connect_to_openai())
            active_sessions[session_id] = agent
        except Exception as e:
            print(f"Failed to start session {session_id}: {e}")

    threading.Thread(target=connect_agent, daemon=True).start()

    return jsonify({
        'session_id': session_id,
        'status': 'connecting'
    })

@bp.route('/send_audio/<session_id>', methods=['POST'])
def send_audio(session_id):
    """Send audio data to the voice agent"""
    if session_id not in active_sessions:
        return jsonify({'error': 'Session not found'}), 404

    agent = active_sessions[session_id]

    if not request.data:
        return jsonify({'error': 'No audio data'}), 400

    # Send audio in background
    def send_audio_async():
        try:
            run_async_in_thread(agent.handle_audio_message(request.data))
        except Exception as e:
            print(f"Error sending audio: {e}")

    executor.submit(send_audio_async)

    return jsonify({'status': 'audio_sent'})

@bp.route('/start_response/<session_id>', methods=['POST'])
def start_response(session_id):
    """Start generating a response"""
    if session_id not in active_sessions:
        return jsonify({'error': 'Session not found'}), 404

    agent = active_sessions[session_id]

    def start_response_async():
        try:
            run_async_in_thread(agent.start_response())
        except Exception as e:
            print(f"Error starting response: {e}")

    executor.submit(start_response_async)

    return jsonify({'status': 'response_started'})

@bp.route('/end_session/<session_id>', methods=['POST'])
def end_session(session_id):
    """End a voice agent session"""
    if session_id in active_sessions:
        agent = active_sessions[session_id]

        def disconnect_async():
            try:
                run_async_in_thread(agent.disconnect())
            except Exception as e:
                print(f"Error disconnecting: {e}")

        executor.submit(disconnect_async)
        del active_sessions[session_id]

    return jsonify({'status': 'session_ended'})