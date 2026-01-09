import urllib.request
import json
import time

def make_request(url, data=None, method='GET'):
    headers = {"Content-Type": "application/json"}
    try:
        if data:
            req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
        else:
            req = urllib.request.Request(url, method=method)
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            print(f"{method} {url} - Status: {response.getcode()}")
            return result
    except Exception as e:
        print(f"Error on {method} {url}: {e}")
        return None

# Test full onboarding flow
print("=== Testing Full Onboarding Flow ===")

# 1. Create user
print("\n1. Creating user...")
user_result = make_request("http://127.0.0.1:5000/student_profile/create_user", {}, "POST")
if user_result:
    user_id = user_result.get('user_id')
    print(f"Created user with ID: {user_id}")
else:
    print("Failed to create user")
    exit(1)

# 2. Start interview
print("\n2. Starting interview...")
interview_result = make_request(f"http://127.0.0.1:5000/onboarding/start_interview/{user_id}", {}, "POST")
print(f"Interview started: {interview_result}")

# 3. Answer questions (simplified)
print("\n3. Answering questions...")
answers = [
    {"step": 1, "answer": "Para viajar y conocer nuevos lugares", "question_type": "motivation"},
    {"step": 2, "answer": "Entender cuando la gente habla inglés", "question_type": "difficulty"},
    {"step": 3, "answer": "No, esta es la primera vez", "question_type": "experience"},
    {"step": 4, "answer": "20-30 minutos al día", "question_type": "time"}
]

for answer_data in answers:
    result = make_request(f"http://127.0.0.1:5000/onboarding/answer_question/{user_id}", answer_data, "POST")
    print(f"Answered question {answer_data['step']}: {result}")
    if result and result.get('completed'):
        print("Interview completed!")
        break

# 4. Start micro diagnostics
print("\n4. Starting micro diagnostics...")
diag_result = make_request(f"http://127.0.0.1:5000/onboarding/start_micro_diagnostics/{user_id}", {}, "POST")
print(f"Diagnostics started: {diag_result}")

# 5. Submit vocab test
print("\n5. Submitting vocab test...")
vocab_answers = [
    {"word": "Hello", "answer": "Hola", "correct": True},
    {"word": "Water", "answer": "Agua", "correct": True},
    {"word": "Happy", "answer": "Feliz", "correct": True}
]
vocab_result = make_request(f"http://127.0.0.1:5000/onboarding/submit_vocab_test/{user_id}", {"answers": vocab_answers}, "POST")
print(f"Vocab test submitted: {vocab_result}")

# 6. Submit writing sample
print("\n6. Submitting writing sample...")
writing_result = make_request(f"http://127.0.0.1:5000/onboarding/submit_writing_sample/{user_id}", {"text": "My name is Juan. I like pizza."}, "POST")
print(f"Writing sample submitted: {writing_result}")

# 7. Submit listening test
print("\n7. Submitting listening test...")
listening_result = make_request(f"http://127.0.0.1:5000/onboarding/submit_listening_test/{user_id}", {"answers": [{"correct": True}]}, "POST")
print(f"Listening test submitted: {listening_result}")

print("\n=== Onboarding Flow Complete ===")