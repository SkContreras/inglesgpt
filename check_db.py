import os
import sys
sys.path.insert(0, 'backend')

os.environ['FLASK_APP'] = 'app.py'
from backend.app import app, db
from sqlalchemy import inspect

with app.app_context():
    inspector = inspect(db.engine)
    print('Tables:', inspector.get_table_names())
