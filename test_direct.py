import sys
import os
sys.path.insert(0, 'backend')

os.environ['FLASK_APP'] = 'app.py'
from backend.app import app, db
from backend.models import User, UserProfile

with app.app_context():
    try:
        print("Testing create_user directly...")

        # Test creating a user
        from modules.student_profile.student_profile import create_user
        from flask import Flask
        from unittest.mock import Mock

        # Mock request
        mock_request = Mock()
        mock_request.get_json.return_value = {}

        # Create a test request context
        with app.test_request_context('/student_profile/create_user', method='POST', json={}):
            result = create_user()
            print(f"Result: {result}")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()