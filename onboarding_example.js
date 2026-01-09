// Ejemplo de uso del sistema de onboarding desde el frontend

// Paso 1: Iniciar entrevista
async function startOnboarding(userId) {
    try {
        const response = await fetch(`/onboarding/start_interview/${userId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });

        const data = await response.json();
        console.log(data.message); // "¡Hola! Soy Roxy, tu tutora de inglés..."

        // Mostrar primera pregunta
        showQuestion(data.current_question);

    } catch (error) {
        console.error('Error starting onboarding:', error);
    }
}

// Paso 2: Responder preguntas de la entrevista
async function answerQuestion(userId, step, answer, questionType) {
    try {
        const response = await fetch(`/onboarding/answer_question/${userId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                step: step,
                answer: answer,
                question_type: questionType
            })
        });

        const data = await response.json();

        if (data.completed) {
            // Entrevista terminada, pasar a diagnósticos
            console.log(data.message);
            startMicroDiagnostics(userId);
        } else {
            // Mostrar siguiente pregunta
            showQuestion(data.current_question);
        }

    } catch (error) {
        console.error('Error answering question:', error);
    }
}

// Paso 3: Iniciar micro-diagnósticos
async function startMicroDiagnostics(userId) {
    try {
        const response = await fetch(`/onboarding/start_micro_diagnostics/${userId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });

        const data = await response.json();
        console.log(data.message);

        // Mostrar test de vocabulario
        showVocabularyTest(data.test);

    } catch (error) {
        console.error('Error starting diagnostics:', error);
    }
}

// Paso 4: Enviar resultados del vocabulario
async function submitVocabularyTest(userId, answers) {
    try {
        const response = await fetch(`/onboarding/submit_vocab_test/${userId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ answers: answers })
        });

        const data = await response.json();
        console.log(data.message);

        // Mostrar siguiente paso: escritura
        showWritingPrompt(data.instruction);

    } catch (error) {
        console.error('Error submitting vocab test:', error);
    }
}

// Paso 5: Enviar muestra de escritura
async function submitWritingSample(userId, text) {
    try {
        const response = await fetch(`/onboarding/submit_writing_sample/${userId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: text })
        });

        const data = await response.json();
        console.log(data.message);

        // Mostrar test de listening
        showListeningTest(data.test);

    } catch (error) {
        console.error('Error submitting writing sample:', error);
    }
}

// Paso 6: Enviar resultados del listening
async function submitListeningTest(userId, answers) {
    try {
        const response = await fetch(`/onboarding/submit_listening_test/${userId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ answers: answers })
        });

        const data = await response.json();

        if (data.completed) {
            console.log('¡Onboarding completado!');
            console.log('Perfil final:', data.final_profile);
            console.log('Plan de aprendizaje:', data.learning_plan);
            console.log('Mensaje personalizado:', data.message);

            // El estudiante ya puede empezar con lecciones normales
            redirectToLessons(userId);
        }

    } catch (error) {
        console.error('Error submitting listening test:', error);
    }
}

// Funciones de UI (ejemplos)
function showQuestion(question) {
    const questionContainer = document.getElementById('question-container');
    questionContainer.innerHTML = `
        <h3>${question.question}</h3>
        <p class="instruction">${question.instruction}</p>
        <div class="options">
            ${question.options.map((option, index) => `
                <button class="option-btn" data-answer="${option}" data-step="${question.step}" data-type="${question.type}">
                    ${option}
                </button>
            `).join('')}
        </div>
        <div class="progress">${question.step ? `Paso ${question.step} de 4` : ''}</div>
    `;

    // Event listeners para botones
    document.querySelectorAll('.option-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const answer = this.dataset.answer;
            const step = parseInt(this.dataset.step);
            const type = this.dataset.type;

            answerQuestion(currentUserId, step, answer, type);
        });
    });
}

function showVocabularyTest(test) {
    const testContainer = document.getElementById('test-container');
    testContainer.innerHTML = `
        <h3>${test.title}</h3>
        <p>${test.instruction}</p>
        <form id="vocab-form">
            ${test.questions.map((q, index) => `
                <div class="question">
                    <p><strong>${q.word}</strong></p>
                    ${q.options.map(option => `
                        <label>
                            <input type="radio" name="q${index}" value="${option}">
                            ${option}
                        </label>
                    `).join('')}
                </div>
            `).join('')}
            <button type="submit">Enviar Respuestas</button>
        </form>
    `;

    document.getElementById('vocab-form').addEventListener('submit', function(e) {
        e.preventDefault();

        const answers = test.questions.map((q, index) => {
            const selected = document.querySelector(`input[name="q${index}"]:checked`);
            return {
                question: q.word,
                answer: selected ? selected.value : null,
                correct: selected && selected.value === q.correct
            };
        });

        submitVocabularyTest(currentUserId, answers);
    });
}

function showWritingPrompt(instruction) {
    const writingContainer = document.getElementById('writing-container');
    writingContainer.innerHTML = `
        <h3>Muestra de Escritura</h3>
        <p>${instruction}</p>
        <textarea id="writing-text" rows="3" placeholder="Escribe aquí..."></textarea>
        <button id="submit-writing">Enviar</button>
    `;

    document.getElementById('submit-writing').addEventListener('click', function() {
        const text = document.getElementById('writing-text').value;
        if (text.trim()) {
            submitWritingSample(currentUserId, text);
        }
    });
}

function showListeningTest(test) {
    const listeningContainer = document.getElementById('listening-container');
    listeningContainer.innerHTML = `
        <h3>${test.title}</h3>
        <p>${test.instruction}</p>
        <audio controls>
            <source src="${test.audio_url}" type="audio/mpeg">
        </audio>
        <p><strong>${test.question}</strong></p>
        <div class="options">
            ${test.options.map(option => `
                <button class="listening-option" data-answer="${option}">
                    ${option}
                </button>
            `).join('')}
        </div>
    `;

    document.querySelectorAll('.listening-option').forEach(btn => {
        btn.addEventListener('click', function() {
            const answer = this.dataset.answer;
            const answers = [{
                question: test.question,
                answer: answer,
                correct: answer === test.correct
            }];

            submitListeningTest(currentUserId, answers);
        });
    });
}

// Inicialización
let currentUserId = null;

function initializeOnboarding(userId) {
    currentUserId = userId;
    startOnboarding(userId);
}

function redirectToLessons(userId) {
    // Redirigir a la aplicación principal de lecciones
    window.location.href = `/lessons?user=${userId}`;
}

// Exportar funciones para uso global
window.OnboardingSystem = {
    initialize: initializeOnboarding,
    startInterview: startOnboarding,
    answerQuestion: answerQuestion,
    startDiagnostics: startMicroDiagnostics,
    submitVocab: submitVocabularyTest,
    submitWriting: submitWritingSample,
    submitListening: submitListeningTest
};