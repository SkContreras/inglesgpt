import os
import sys
sys.path.insert(0, 'backend')

os.environ['FLASK_APP'] = 'app.py'
from backend.app import app, db
from backend.models import User, UserProfile

with app.app_context():
    # Create user 2
    user2 = User(username='test_user2', level='A1')
    db.session.add(user2)
    db.session.flush()

    profile2 = UserProfile(user_id=user2.id)
    db.session.add(profile2)
    db.session.commit()

    users = User.query.all()
    print(f"Number of users: {len(users)}")
    for user in users:
        print(f"User ID: {user.id}, Username: {user.username}, Level: {user.level}")
