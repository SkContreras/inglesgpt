import urllib.request
import json
import time

def send_message(user_id, message, context_type='general_chat'):
    url = "http://127.0.0.1:5000/ai_core/generate_response"
    headers = {"Content-Type": "application/json"}
    data = {
        "user_id": user_id,
        "message": message,
        "level": "intermediate",
        "context_type": context_type,
        "session_id": "test_session"
    }

    try:
        req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            print(f"User: {message}")
            print(f"Roxy: {result['response']}")
            print("---")
            return result['response']
    except Exception as e:
        print(f"Error: {e}")
        return None

def get_chat_history(user_id):
    url = f"http://127.0.0.1:5000/ai_core/get_chat_history/{user_id}"
    try:
        with urllib.request.urlopen(url) as response:
            result = json.loads(response.read().decode('utf-8'))
            print(f"Chat history for user {user_id}:")
            for msg in result['chat_history']:
                print(f"{msg['role']}: {msg['content'][:50]}...")
            print("---")
    except Exception as e:
        print(f"Error getting history: {e}")

if __name__ == "__main__":
    # Test with user_id=1 (assuming it exists from previous tests)
    user_id = 1

    # Send a series of messages to test memory
    messages = [
        "Hola, mi nombre es Juan",
        "¿Cómo te llamas tú?",
        "¿Qué podemos hacer juntos?",
        "Háblame sobre gramática básica",
        "¿Puedes recordarme mi nombre?"
    ]

    for msg in messages:
        send_message(user_id, msg)
        time.sleep(1)  # Small delay

    # Get chat history
    get_chat_history(user_id)