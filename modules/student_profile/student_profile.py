from flask import Blueprint, request, jsonify
from backend.models import db, User, UserProfile, Vocabulary, GrammarPattern, PronunciationIssue, TopicKnowledge, DetailedSkillProgress, SessionData, LearningGoal, ErrorPattern, ComprehensionLevel, FluencyMetrics
from datetime import datetime
import json

bp = Blueprint('student_profile', __name__)

@bp.route('/create_user', methods=['POST'])
def create_user():
    """Create a new user (simplified for demo purposes)"""
    try:
        data = request.get_json()
        username = data.get('username', f'user_{int(datetime.utcnow().timestamp())}')

        # Create user
        user = User(username=username, level='A1')
        db.session.add(user)
        db.session.flush()  # Get the user ID

        # Create empty profile
        profile = UserProfile(user_id=user.id)
        db.session.add(profile)

        db.session.commit()

        return jsonify({
            'user_id': user.id,
            'username': user.username,
            'message': 'User created successfully'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/get_profile/<int:user_id>', methods=['GET'])
def get_student_profile(user_id):
    """Get comprehensive student profile"""
    try:
        user = User.query.get_or_404(user_id)

        # Get all related data
        profile = user.profile
        vocabulary = Vocabulary.query.filter_by(user_id=user_id).all()
        grammar_patterns = GrammarPattern.query.filter_by(user_id=user_id).all()
        pronunciation_issues = PronunciationIssue.query.filter_by(user_id=user_id).all()
        topic_knowledge = TopicKnowledge.query.filter_by(user_id=user_id).all()
        skill_progress = DetailedSkillProgress.query.filter_by(user_id=user_id).order_by(DetailedSkillProgress.date.desc()).limit(50).all()
        recent_sessions = SessionData.query.filter_by(user_id=user_id).order_by(SessionData.start_time.desc()).limit(20).all()
        goals = LearningGoal.query.filter_by(user_id=user_id).all()
        error_patterns = ErrorPattern.query.filter_by(user_id=user_id).order_by(ErrorPattern.frequency.desc()).limit(10).all()
        comprehension_levels = ComprehensionLevel.query.filter_by(user_id=user_id).order_by(ComprehensionLevel.date.desc()).limit(20).all()
        fluency_metrics = FluencyMetrics.query.filter_by(user_id=user_id).order_by(FluencyMetrics.date.desc()).limit(20).all()

        # Calculate aggregates
        vocab_stats = {
            'total_words': len(vocabulary),
            'known_words': len([v for v in vocabulary if v.status == 'known']),
            'learning_words': len([v for v in vocabulary if v.status == 'learning']),
            'struggling_words': len([v for v in vocabulary if v.status == 'struggling']),
            'mastered_words': len([v for v in vocabulary if v.status == 'mastered'])
        }

        skill_averages = {}
        for skill in ['speaking', 'listening', 'reading', 'writing']:
            skill_records = [s for s in skill_progress if s.skill_area == skill]
            if skill_records:
                skill_averages[skill] = sum(r.score for r in skill_records) / len(skill_records)

        response_data = {
            'user': {
                'id': user.id,
                'username': user.username,
                'level': user.level,
                'created_at': user.created_at.isoformat() if user.created_at else None
            },
            'profile': {
                'native_language': profile.native_language if profile else None,
                'learning_style': profile.learning_style if profile else None,
                'preferred_topics': profile.preferred_topics if profile else [],
                'avoided_topics': profile.avoided_topics if profile else [],
                'motivation_level': profile.motivation_level if profile else None,
                'study_frequency': profile.study_frequency if profile else None
            } if profile else None,
            'vocabulary_stats': vocab_stats,
            'skill_averages': skill_averages,
            'recent_sessions': [{
                'type': s.session_type,
                'start_time': s.start_time.isoformat(),
                'duration': s.duration_minutes,
                'mood_rating': s.mood_rating,
                'difficulty_rating': s.difficulty_rating
            } for s in recent_sessions],
            'active_goals': [{
                'description': g.description,
                'target_date': g.target_date.isoformat() if g.target_date else None,
                'progress_percentage': g.progress_percentage,
                'status': g.status
            } for g in goals if g.status == 'active'],
            'top_error_patterns': [{
                'category': e.error_category,
                'error_type': e.error_type,
                'frequency': e.frequency,
                'last_occurred': e.last_occurred.isoformat() if e.last_occurred else None
            } for e in error_patterns],
            'recent_fluency': [{
                'date': f.date.isoformat(),
                'words_per_minute': f.words_per_minute,
                'pronunciation_accuracy': f.pronunciation_accuracy
            } for f in fluency_metrics]
        }

        return jsonify(response_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/update_profile/<int:user_id>', methods=['POST'])
def update_student_profile(user_id):
    """Update student profile information"""
    try:
        data = request.get_json()
        user = User.query.get_or_404(user_id)

        # Update or create profile
        if not user.profile:
            profile = UserProfile(user_id=user_id)
            db.session.add(profile)
        else:
            profile = user.profile

        # Update profile fields
        if 'native_language' in data:
            profile.native_language = data['native_language']
        if 'learning_style' in data:
            profile.learning_style = data['learning_style']
        if 'preferred_topics' in data:
            profile.preferred_topics = json.dumps(data['preferred_topics'])
        if 'avoided_topics' in data:
            profile.avoided_topics = json.dumps(data['avoided_topics'])
        if 'motivation_level' in data:
            profile.motivation_level = data['motivation_level']
        if 'study_frequency' in data:
            profile.study_frequency = data['study_frequency']

        db.session.commit()
        return jsonify({'message': 'Profile updated successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/add_vocabulary/<int:user_id>', methods=['POST'])
def add_vocabulary(user_id):
    """Add or update vocabulary for a student"""
    try:
        data = request.get_json()
        word = data.get('word')
        if not word:
            return jsonify({'error': 'Word is required'}), 400

        # Check if word already exists
        vocab = Vocabulary.query.filter_by(user_id=user_id, word=word).first()
        if not vocab:
            vocab = Vocabulary(user_id=user_id, word=word)
            db.session.add(vocab)

        # Update fields
        if 'status' in data:
            vocab.status = data['status']
        if 'part_of_speech' in data:
            vocab.part_of_speech = data['part_of_speech']
        if 'difficulty_level' in data:
            vocab.difficulty_level = data['difficulty_level']
        if 'contexts_used' in data:
            vocab.contexts_used = json.dumps(data['contexts_used'])

        vocab.last_practiced = datetime.utcnow()
        vocab.practice_count = (vocab.practice_count or 0) + 1

        if data.get('correct', False):
            vocab.correct_usage_count = (vocab.correct_usage_count or 0) + 1
        else:
            vocab.incorrect_usage_count = (vocab.incorrect_usage_count or 0) + 1

        db.session.commit()
        return jsonify({'message': 'Vocabulary updated successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/start_session/<int:user_id>', methods=['POST'])
def start_learning_session(user_id):
    """Start tracking a learning session"""
    try:
        data = request.get_json()
        session = SessionData(
            user_id=user_id,
            session_type=data.get('session_type', 'practice'),
            start_time=datetime.utcnow(),
            mood_rating=data.get('mood_rating'),
            difficulty_rating=data.get('difficulty_rating')
        )
        db.session.add(session)
        db.session.commit()

        return jsonify({
            'session_id': session.id,
            'message': 'Session started successfully'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/end_session/<int:session_id>', methods=['POST'])
def end_learning_session(session_id):
    """End tracking a learning session"""
    try:
        session = SessionData.query.get_or_404(session_id)
        data = request.get_json()

        session.end_time = datetime.utcnow()
        session.duration_minutes = data.get('duration_minutes')
        if 'mood_rating' in data:
            session.mood_rating = data['mood_rating']
        if 'difficulty_rating' in data:
            session.difficulty_rating = data['difficulty_rating']
        if 'notes' in data:
            session.notes = data['notes']
        if 'activities_completed' in data:
            session.activities_completed = json.dumps(data['activities_completed'])
        if 'words_practiced' in data:
            session.words_practiced = json.dumps(data['words_practiced'])
        if 'skills_focused' in data:
            session.skills_focused = json.dumps(data['skills_focused'])

        db.session.commit()
        return jsonify({'message': 'Session ended successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/record_skill_progress/<int:user_id>', methods=['POST'])
def record_skill_progress(user_id):
    """Record detailed skill progress"""
    try:
        data = request.get_json()
        progress = DetailedSkillProgress(
            user_id=user_id,
            skill_area=data['skill_area'],
            sub_skill=data.get('sub_skill'),
            score=data['score'],
            max_score=data.get('max_score', 100.0),
            assessment_type=data.get('assessment_type', 'practice'),
            duration_minutes=data.get('duration_minutes'),
            feedback=data.get('feedback'),
            improvement_areas=json.dumps(data.get('improvement_areas', []))
        )
        db.session.add(progress)
        db.session.commit()

        return jsonify({'message': 'Skill progress recorded successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/record_error/<int:user_id>', methods=['POST'])
def record_error(user_id):
    """Record an error pattern"""
    try:
        data = request.get_json()
        error_type = data.get('error_type')
        category = data.get('category', 'grammar')

        # Check if error pattern already exists
        error_pattern = ErrorPattern.query.filter_by(
            user_id=user_id,
            error_category=category,
            error_type=error_type
        ).first()

        if not error_pattern:
            error_pattern = ErrorPattern(
                user_id=user_id,
                error_category=category,
                error_type=error_type
            )
            db.session.add(error_pattern)

        error_pattern.frequency = (error_pattern.frequency or 0) + 1
        error_pattern.last_occurred = datetime.utcnow()

        if 'examples' in data:
            error_pattern.examples = json.dumps(data['examples'])

        db.session.commit()
        return jsonify({'message': 'Error pattern recorded successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
