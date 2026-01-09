from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from sqlalchemy import JSON

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    level = db.Column(db.String(10), default='A1')  # CEFR levels
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    # Extended profile relationships
    profile = db.relationship('UserProfile', backref='user', uselist=False)
    vocabulary = db.relationship('Vocabulary', backref='user')
    progress_records = db.relationship('DetailedSkillProgress', backref='user')
    sessions = db.relationship('SessionData', backref='user')
    goals = db.relationship('LearningGoal', backref='user')

class UserProfile(db.Model):
    """Extended user profile with comprehensive learning data"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    native_language = db.Column(db.String(50))
    learning_style = db.Column(db.String(20))  # visual, auditory, kinesthetic, mixed
    preferred_topics = db.Column(JSON)  # list of topics they enjoy
    avoided_topics = db.Column(JSON)  # topics they struggle with
    motivation_level = db.Column(db.Integer)  # 1-10 scale
    study_frequency = db.Column(db.String(20))  # daily, weekly, irregular
    time_zone = db.Column(db.String(50))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Vocabulary(db.Model):
    """Tracks known words, struggling words, and vocabulary progress"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    word = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), nullable=False)  # known, learning, struggling, mastered
    part_of_speech = db.Column(db.String(20))  # noun, verb, adjective, etc.
    difficulty_level = db.Column(db.String(10))  # A1, B1, C1, etc.
    first_encountered = db.Column(db.DateTime, default=datetime.utcnow)
    last_practiced = db.Column(db.DateTime, default=datetime.utcnow)
    practice_count = db.Column(db.Integer, default=0)
    correct_usage_count = db.Column(db.Integer, default=0)
    incorrect_usage_count = db.Column(db.Integer, default=0)
    contexts_used = db.Column(JSON)  # sentences where word was used
    synonyms_known = db.Column(JSON)  # related words they know
    antonyms_known = db.Column(JSON)  # opposite words they know

class GrammarPattern(db.Model):
    """Tracks grammar points and patterns"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    pattern_name = db.Column(db.String(100), nullable=False)  # present_simple, past_perfect, etc.
    category = db.Column(db.String(50))  # tense, structure, punctuation, etc.
    difficulty_level = db.Column(db.String(10))
    status = db.Column(db.String(20))  # not_started, learning, struggling, mastered
    first_introduced = db.Column(db.DateTime, default=datetime.utcnow)
    last_practiced = db.Column(db.DateTime, default=datetime.utcnow)
    practice_count = db.Column(db.Integer, default=0)
    accuracy_rate = db.Column(db.Float, default=0.0)  # percentage correct
    common_errors = db.Column(JSON)  # frequent mistakes in this pattern
    examples_mastered = db.Column(JSON)  # example sentences they can handle

class PronunciationIssue(db.Model):
    """Tracks specific pronunciation problems"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    word_or_phrase = db.Column(db.String(200), nullable=False)
    issue_type = db.Column(db.String(50))  # accent, stress, intonation, consonant, vowel
    severity = db.Column(db.Integer)  # 1-10 scale
    first_noted = db.Column(db.DateTime, default=datetime.utcnow)
    last_assessed = db.Column(db.DateTime, default=datetime.utcnow)
    improvement_notes = db.Column(db.Text)
    audio_samples = db.Column(JSON)  # links to audio recordings

class TopicKnowledge(db.Model):
    """Tracks knowledge of conversation topics"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    topic_name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50))  # work, travel, hobbies, etc.
    familiarity_level = db.Column(db.Integer)  # 1-10 scale
    vocabulary_coverage = db.Column(db.Float)  # percentage of topic vocab known
    last_discussed = db.Column(db.DateTime, default=datetime.utcnow)
    discussion_count = db.Column(db.Integer, default=0)
    confidence_level = db.Column(db.Integer)  # 1-10 scale
    related_topics = db.Column(JSON)  # connected topics they know

class DetailedSkillProgress(db.Model):
    """Detailed breakdown of skill progress"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    skill_area = db.Column(db.String(30), nullable=False)  # speaking, listening, reading, writing
    sub_skill = db.Column(db.String(50))  # fluency, pronunciation, comprehension, etc.
    score = db.Column(db.Float, nullable=False)
    max_score = db.Column(db.Float, default=100.0)
    assessment_type = db.Column(db.String(50))  # quiz, conversation, exercise, etc.
    date = db.Column(db.DateTime, default=datetime.utcnow)
    duration_minutes = db.Column(db.Integer)  # how long the assessment took
    feedback = db.Column(db.Text)
    improvement_areas = db.Column(JSON)  # specific areas to work on

class SessionData(db.Model):
    """Tracks learning sessions and time spent"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    session_type = db.Column(db.String(50))  # practice, lesson, assessment, free_conversation
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime)
    duration_minutes = db.Column(db.Integer)
    activities_completed = db.Column(JSON)  # list of activities done
    words_practiced = db.Column(JSON)  # vocabulary worked on
    skills_focused = db.Column(JSON)  # skills practiced
    mood_rating = db.Column(db.Integer)  # 1-10 scale
    difficulty_rating = db.Column(db.Integer)  # 1-10 scale
    notes = db.Column(db.Text)

class LearningGoal(db.Model):
    """User learning objectives"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    goal_type = db.Column(db.String(50))  # short_term, long_term, skill_specific
    description = db.Column(db.Text, nullable=False)
    target_date = db.Column(db.DateTime)
    target_level = db.Column(db.String(10))  # CEFR level to reach
    status = db.Column(db.String(20), default='active')  # active, completed, paused
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    progress_percentage = db.Column(db.Float, default=0.0)

class ErrorPattern(db.Model):
    """Recurring errors and patterns"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    error_category = db.Column(db.String(50))  # grammar, vocabulary, pronunciation, etc.
    error_type = db.Column(db.String(100))  # specific error like 'subject-verb agreement'
    frequency = db.Column(db.Integer, default=0)  # how many times occurred
    first_occurred = db.Column(db.DateTime, default=datetime.utcnow)
    last_occurred = db.Column(db.DateTime, default=datetime.utcnow)
    examples = db.Column(JSON)  # sample sentences with the error
    correction_attempts = db.Column(db.Integer, default=0)
    success_rate = db.Column(db.Float, default=0.0)

class ComprehensionLevel(db.Model):
    """Reading and listening comprehension tracking"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content_type = db.Column(db.String(30))  # reading, listening
    difficulty_level = db.Column(db.String(10))
    topic = db.Column(db.String(100))
    comprehension_score = db.Column(db.Float)  # percentage understood
    date = db.Column(db.DateTime, default=datetime.utcnow)
    time_spent = db.Column(db.Integer)  # minutes
    questions_answered = db.Column(db.Integer)
    questions_correct = db.Column(db.Integer)
    feedback = db.Column(db.Text)

class FluencyMetrics(db.Model):
    """Speaking fluency and speed tracking"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    words_per_minute = db.Column(db.Float)
    pauses_per_minute = db.Column(db.Float)
    filler_words_per_minute = db.Column(db.Float)  # um, uh, like, etc.
    pronunciation_accuracy = db.Column(db.Float)  # percentage
    date = db.Column(db.DateTime, default=datetime.utcnow)
    context = db.Column(db.String(100))  # conversation topic, presentation, etc.
    recording_length_seconds = db.Column(db.Integer)

class Message(db.Model):
    """Stores conversation messages for AI memory"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # user, assistant, system
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    session_id = db.Column(db.String(100))  # optional session identifier
    context_type = db.Column(db.String(50))  # general_chat, onboarding, exercise, etc.

# Legacy models for backward compatibility
class Progress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    skill = db.Column(db.String(20), nullable=False)  # speaking, listening, etc.
    score = db.Column(db.Float, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)

class Error(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    error_type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
