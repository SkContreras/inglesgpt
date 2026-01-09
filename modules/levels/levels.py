from flask import Blueprint, request, jsonify
from backend.models import db, User, Progress

bp = Blueprint('levels', __name__)

CEFR_LEVELS = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']

@bp.route('/get_level/<int:user_id>', methods=['GET'])
def get_level(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    return jsonify({'level': user.level})

@bp.route('/update_progress', methods=['POST'])
def update_progress():
    data = request.get_json()
    user_id = data.get('user_id')
    skill = data.get('skill')
    score = data.get('score')

    progress = Progress()
    progress.user_id = user_id
    progress.skill = skill
    progress.score = score
    db.session.add(progress)
    db.session.commit()

    # Calculate average score and update level if needed
    avg_scores = db.session.query(db.func.avg(Progress.score)).filter_by(user_id=user_id).group_by(Progress.skill).all()
    if avg_scores:
        overall_avg = sum([s[0] for s in avg_scores]) / len(avg_scores)
        new_level = calculate_level(overall_avg)
        user = User.query.get(user_id)
        if user and new_level != user.level:
            user.level = new_level
            db.session.commit()

    return jsonify({'message': 'Progress updated'})

def calculate_level(avg_score):
    if avg_score >= 9:
        return 'C2'
    elif avg_score >= 8:
        return 'C1'
    elif avg_score >= 7:
        return 'B2'
    elif avg_score >= 6:
        return 'B1'
    elif avg_score >= 5:
        return 'A2'
    else:
        return 'A1'

