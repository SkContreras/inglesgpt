from flask import Blueprint, request, jsonify
from backend.models import db, User, UserProfile, Vocabulary, DetailedSkillProgress, ComprehensionLevel, FluencyMetrics
from datetime import datetime
import json
import os
import yaml

bp = Blueprint('onboarding', __name__)

# Load prompts from YAML
prompts_path = os.path.join(os.path.dirname(__file__), '..', '..', 'backend', 'prompts', 'onboarding.yml')
with open(prompts_path, 'r', encoding='utf-8') as f:
    prompts = yaml.safe_load(f)

class StudentProfiler:
    """Clase para analizar respuestas y crear perfil del estudiante"""

    def __init__(self):
        self.profile = {
            "nivel": "A1",
            "fortalezas": [],
            "debilidades": [],
            "objetivo": "",
            "ritmo": "medio",
            "confianza": "baja",
            "estilo_aprendizaje": "",
            "tiempo_disponible": "",
            "experiencia_previa": "",
            "temas_interes": []
        }

    def analyze_motivation_response(self, response):
        """Analiza respuesta sobre motivación"""
        motivation_keywords = {
            "trabajo": ["trabajo", "empleo", "carrera", "profesional", "oficina"],
            "videojuegos": ["juegos", "gaming", "videojuegos", "jugar"],
            "viajes": ["viajar", "turismo", "vacaciones", "paises"],
            "pareja": ["novia", "novio", "pareja", "amor", "relacion"],
            "estudio": ["estudiar", "universidad", "escuela", "academico"],
            "amigos": ["amigos", "social", "conversar", "reuniones"]
        }

        response_lower = response.lower()
        for category, keywords in motivation_keywords.items():
            if any(keyword in response_lower for keyword in keywords):
                self.profile["objetivo"] = category
                self.profile["temas_interes"].append(category)
                break

    def analyze_difficulty_response(self, response):
        """Analiza respuesta sobre dificultades"""
        difficulty_areas = {
            "listening": ["entender", "escuchar", "comprender", "oir"],
            "pronunciacion": ["pronunciar", "hablar", "decir", "articular"],
            "writing": ["escribir", "escritura", "escribo"],
            "grammar": ["gramatica", "reglas", "estructura"],
            "vocabulary": ["vocabulario", "palabras", "memorizar"]
        }

        response_lower = response.lower()
        weaknesses = []
        for area, keywords in difficulty_areas.items():
            if any(keyword in response_lower for keyword in keywords):
                weaknesses.append(area)

        self.profile["debilidades"] = weaknesses

    def analyze_experience_response(self, response):
        """Analiza experiencia previa"""
        if "nada" in response.lower() or "no" in response.lower():
            self.profile["experiencia_previa"] = "ninguna"
            self.profile["nivel"] = "A1"
        elif "basico" in response.lower() or "escuela" in response.lower():
            self.profile["experiencia_previa"] = "basico"
            self.profile["nivel"] = "A1"
        elif "intermedio" in response.lower():
            self.profile["experiencia_previa"] = "intermedio"
            self.profile["nivel"] = "B1"
        else:
            self.profile["experiencia_previa"] = "avanzado"
            self.profile["nivel"] = "B2"

    def analyze_time_response(self, response):
        """Analiza tiempo disponible"""
        if "10" in response or "15" in response:
            self.profile["tiempo_disponible"] = "corto"
            self.profile["ritmo"] = "lento"
        elif "20" in response or "30" in response:
            self.profile["tiempo_disponible"] = "medio"
            self.profile["ritmo"] = "medio"
        elif "hora" in response or "60" in response:
            self.profile["tiempo_disponible"] = "largo"
            self.profile["ritmo"] = "rapido"

    def analyze_vocabulary_test(self, answers):
        """Analiza resultados del test de vocabulario"""
        correct_count = sum(1 for answer in answers if answer.get('correct', False))

        if correct_count >= 8:
            self.profile["fortalezas"].append("vocabulary")
            if self.profile["nivel"] == "A0":
                self.profile["nivel"] = "A1"
        elif correct_count >= 5:
            if "vocabulary" not in self.profile["debilidades"]:
                self.profile["debilidades"].append("vocabulary")

    def analyze_writing_sample(self, text):
        """Analiza muestra de escritura"""
        # Análisis simple basado en longitud y complejidad
        words = text.split()
        word_count = len(words)

        # Detectar errores comunes
        errors = []
        if any(word in text.lower() for word in ["i", "i'm", "i've"]):
            errors.append("capitalization")

        # Evaluar complejidad
        complex_words = [w for w in words if len(w) > 6]
        complexity_score = len(complex_words) / max(word_count, 1)

        if complexity_score > 0.3:
            self.profile["fortalezas"].append("writing")
        elif word_count < 10:
            self.profile["debilidades"].append("writing")

    def analyze_listening_test(self, answers):
        """Analiza resultados del test de listening"""
        correct_count = sum(1 for answer in answers if answer.get('correct', False))

        if correct_count >= 3:
            self.profile["fortalezas"].append("listening")
        else:
            self.profile["debilidades"].append("listening")

    def get_learning_plan(self):
        """Genera plan de aprendizaje personalizado basado en perfil"""
        plan = {
            "nivel_inicial": self.profile["nivel"],
            "enfoque_principal": "",
            "actividades_semanales": [],
            "tiempo_por_sesion": "",
            "tono_tutor": "",
            "mensaje_personalizado": ""
        }

        # Definir enfoque principal
        if "listening" in self.profile["debilidades"]:
            plan["enfoque_principal"] = "listening"
        elif "pronunciacion" in self.profile["debilidades"]:
            plan["enfoque_principal"] = "pronunciation"
        elif "grammar" in self.profile["debilidades"]:
            plan["enfoque_principal"] = "grammar"
        else:
            plan["enfoque_principal"] = "conversation"

        # Definir tiempo por sesión
        if self.profile["tiempo_disponible"] == "corto":
            plan["tiempo_por_sesion"] = "10-15 minutos"
        elif self.profile["tiempo_disponible"] == "medio":
            plan["tiempo_por_sesion"] = "20-30 minutos"
        else:
            plan["tiempo_por_sesion"] = "45-60 minutos"

        # Definir tono del tutor
        if self.profile["confianza"] == "baja":
            plan["tono_tutor"] = "muy_paciente"
        elif self.profile["confianza"] == "media":
            plan["tono_tutor"] = "paciente"
        else:
            plan["tono_tutor"] = "motivador"

        # Generar mensaje personalizado
        objetivo_text = {
            "trabajo": "conversaciones profesionales",
            "videojuegos": "terminología de juegos",
            "viajes": "frases de viaje",
            "pareja": "conversaciones personales",
            "estudio": "vocabulario académico",
            "amigos": "charlas informales"
        }.get(self.profile["objetivo"], "conversaciones cotidianas")

        plan["mensaje_personalizado"] = f"Con base en lo que me contaste, empezaremos con {objetivo_text} y nos enfocaremos en {plan['enfoque_principal']}. Tendremos sesiones de {plan['tiempo_por_sesion']} que se adapten a tu ritmo."

        # Definir actividades semanales
        base_activities = ["vocabulario básico", "frases útiles"]
        if plan["enfoque_principal"] == "listening":
            base_activities.extend(["listening diario", "repetición de audio"])
        if "pronunciacion" in self.profile["debilidades"]:
            base_activities.append("ejercicios de pronunciación")
        if self.profile["objetivo"] == "videojuegos":
            base_activities.append("vocabulario de gaming")

        plan["actividades_semanales"] = base_activities[:4]  # Máximo 4 actividades

        return plan

# Instancia global del profiler
profiler = StudentProfiler()

@bp.route('/start_interview/<int:user_id>', methods=['POST'])
def start_interview(user_id):
    """Inicia la entrevista conversacional"""
    try:
        user = User.query.get_or_404(user_id)

        # Reiniciar profiler para nuevo usuario
        global profiler
        profiler = StudentProfiler()

        first_question = {
            "step": 1,
            "type": "motivation",
            "question": "¿Por qué quieres aprender inglés? (puedes elegir más de una opción)",
            "options": [
                "Para mi trabajo o carrera profesional",
                "Para jugar videojuegos en inglés",
                "Para viajar y conocer nuevos lugares",
                "Para hablar con mi pareja o amigos",
                "Por motivos académicos o de estudio",
                "Otro motivo (cuéntame)"
            ],
            "instruction": "Elige la opción que más se parezca a tu situación, o cuéntame tu razón personal."
        }

        return jsonify({
            "message": "¡Hola! Soy Roxy, tu tutora de inglés. Vamos a conocernos un poco para crear el mejor plan de aprendizaje para ti.",
            "current_question": first_question
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/answer_question/<int:user_id>', methods=['POST'])
def answer_question(user_id):
    """Procesa respuesta de entrevista y devuelve siguiente pregunta"""
    try:
        data = request.get_json()
        step = data.get('step')
        answer = data.get('answer')
        question_type = data.get('question_type')

        # Analizar respuesta según tipo de pregunta
        if question_type == "motivation":
            profiler.analyze_motivation_response(answer)
        elif question_type == "difficulty":
            profiler.analyze_difficulty_response(answer)
        elif question_type == "experience":
            profiler.analyze_experience_response(answer)
        elif question_type == "time":
            profiler.analyze_time_response(answer)

        # Determinar siguiente pregunta
        next_step = step + 1
        next_question = None

        if next_step == 2:
            next_question = {
                "step": 2,
                "type": "difficulty",
                "question": "¿Qué te cuesta más cuando intentas usar inglés?",
                "options": [
                    "Entender cuando la gente habla inglés",
                    "Pronunciar las palabras correctamente",
                    "Escribir textos o mensajes",
                    "Recordar las reglas de gramática",
                    "Aprender y recordar nuevas palabras",
                    "Todo me cuesta más o menos igual"
                ],
                "instruction": "Elige lo que más se parezca a tu experiencia."
            }
        elif next_step == 3:
            next_question = {
                "step": 3,
                "type": "experience",
                "question": "¿Has estudiado inglés antes?",
                "options": [
                    "No, esta es la primera vez",
                    "Sí, lo básico en la escuela",
                    "Sí, tengo nivel intermedio",
                    "Sí, estudié bastante pero lo olvidé",
                    "Otro (cuéntame)"
                ],
                "instruction": "Esto me ayuda a saber por dónde empezar."
            }
        elif next_step == 4:
            next_question = {
                "step": 4,
                "type": "time",
                "question": "¿Cuánto tiempo puedes dedicar al estudio normalmente?",
                "options": [
                    "10-15 minutos al día",
                    "20-30 minutos al día",
                    "45-60 minutos al día",
                    "Más de 1 hora cuando puedo",
                    "Depende del día, pero quiero algo flexible"
                ],
                "instruction": "Así ajusto la duración de nuestras sesiones."
            }
        elif next_step == 5:
            # Finalizar entrevista y mostrar perfil preliminar
            return jsonify({
                "completed": True,
                "preliminary_profile": profiler.profile,
                "message": "¡Gracias por contarme sobre ti! Ahora vamos a hacer unas pruebas muy cortitas para conocerte mejor.",
                "next_phase": "micro_diagnostics"
            })

        return jsonify({
            "current_question": next_question,
            "progress": f"Paso {next_step} de 4"
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/start_micro_diagnostics/<int:user_id>', methods=['POST'])
def start_micro_diagnostics(user_id):
    """Inicia los micro-diagnósticos después de la entrevista"""
    try:
        # Test de vocabulario muy básico
        vocab_test = {
            "type": "vocabulary",
            "title": "Test de Vocabulario",
            "instruction": "Selecciona el significado correcto de cada palabra:",
            "questions": [
                {
                    "word": "Hello",
                    "options": ["Adiós", "Hola", "Gracias", "Por favor"],
                    "correct": "Hola"
                },
                {
                    "word": "Water",
                    "options": ["Agua", "Fuego", "Tierra", "Aire"],
                    "correct": "Agua"
                },
                {
                    "word": "Happy",
                    "options": ["Triste", "Enojado", "Feliz", "Cansado"],
                    "correct": "Feliz"
                }
            ]
        }

        return jsonify({
            "diagnostic_type": "vocabulary",
            "test": vocab_test,
            "message": "Empecemos con algo muy sencillo. No hay presión, solo quiero ver qué palabras ya conoces."
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/submit_vocab_test/<int:user_id>', methods=['POST'])
def submit_vocab_test(user_id):
    """Procesa resultados del test de vocabulario"""
    try:
        data = request.get_json()
        answers = data.get('answers', [])

        profiler.analyze_vocabulary_test(answers)

        # Pasar al siguiente diagnóstico
        return jsonify({
            "completed": True,
            "next_diagnostic": "writing_sample",
            "message": "¡Muy bien! Ahora escribe una frase muy corta presentándote.",
            "instruction": "Ejemplo: 'My name is [tu nombre]. I like [algo que te gusta].' No importa si te equivocas, solo quiero verte escribir."
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/submit_writing_sample/<int:user_id>', methods=['POST'])
def submit_writing_sample(user_id):
    """Procesa muestra de escritura"""
    try:
        data = request.get_json()
        text = data.get('text', '')

        profiler.analyze_writing_sample(text)

        # Test de listening muy básico con audio generado
        listening_test = {
            "type": "listening",
            "title": "Test de Comprensión Auditiva",
            "instruction": "Escucha esta frase y selecciona lo que escuchaste:",
            "text": "Hello, how are you?",
            "question": "¿Qué escuchaste?",
            "options": [
                "Hello, how are you?",
                "Goodbye, see you later",
                "Thank you very much",
                "What's your name?"
            ],
            "correct": "Hello, how are you?"
        }

        return jsonify({
            "completed": True,
            "next_diagnostic": "listening_test",
            "test": listening_test,
            "message": "¡Genial! Ahora un test de escucha muy fácil."
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/submit_listening_test/<int:user_id>', methods=['POST'])
def submit_listening_test(user_id):
    """Procesa resultados del test de listening y genera perfil final"""
    try:
        data = request.get_json()
        answers = data.get('answers', [])

        profiler.analyze_listening_test(answers)

        # Generar perfil final y plan de aprendizaje
        final_profile = profiler.profile
        learning_plan = profiler.get_learning_plan()

        # Guardar perfil en base de datos
        user_profile = UserProfile.query.filter_by(user_id=user_id).first()
        if not user_profile:
            user_profile = UserProfile(user_id=user_id)
            db.session.add(user_profile)

        user_profile.learning_style = final_profile.get("estilo_aprendizaje", "")
        user_profile.preferred_topics = json.dumps(final_profile.get("temas_interes", []))
        user_profile.motivation_level = 7 if final_profile["confianza"] == "alta" else 5
        user_profile.study_frequency = final_profile.get("ritmo", "medio")

        # Actualizar nivel del usuario
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': f'User with id {user_id} not found'}), 404
        user.level = final_profile["nivel"]

        db.session.commit()

        return jsonify({
            "completed": True,
            "final_profile": final_profile,
            "learning_plan": learning_plan,
            "message": "¡Listo! Ya te conozco mucho mejor. Aquí tienes tu plan personalizado de aprendizaje.",
            "ready_for_lessons": True
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/get_student_profile/<int:user_id>', methods=['GET'])
def get_student_profile(user_id):
    """Obtiene el perfil completo del estudiante para la IA"""
    try:
        user = User.query.get_or_404(user_id)
        profile = User.query.get_or_404(user_id).profile

        # Obtener datos adicionales
        vocab_count = Vocabulary.query.filter_by(user_id=user_id).count()
        skill_records = DetailedSkillProgress.query.filter_by(user_id=user_id).order_by(DetailedSkillProgress.date.desc()).limit(10).all()

        ai_context = {
            "student_info": {
                "level": user.level,
                "native_language": profile.native_language if profile else None,
                "learning_style": profile.learning_style if profile else None,
                "motivation_level": profile.motivation_level if profile else 5,
                "study_frequency": profile.study_frequency if profile else "medio",
                "preferred_topics": profile.preferred_topics if profile else [],
                "avoided_topics": profile.avoided_topics if profile else []
            },
            "vocabulary_known": vocab_count,
            "recent_performance": [{
                "skill": record.skill_area,
                "sub_skill": record.sub_skill,
                "score": record.score,
                "date": record.date.isoformat()
            } for record in skill_records],
            "strengths": profiler.profile.get("fortalezas", []),
            "weaknesses": profiler.profile.get("debilidades", []),
            "learning_goal": profiler.profile.get("objetivo", ""),
            "comfortable_pace": profiler.profile.get("ritmo", "medio")
        }

        return jsonify(ai_context)

    except Exception as e:
        return jsonify({'error': str(e)}), 500
