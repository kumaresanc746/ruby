/**
 * Exam page JavaScript - handles timer and auto-submit
 */

let timeRemaining = examDuration; // in seconds
let timerInterval = null;

/**
 * Format time in MM:SS format
 */
function formatTime(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

/**
 * Update timer display
 */
function updateTimer() {
    const timerDisplay = document.getElementById('timer-display');
    if (timerDisplay) {
        timerDisplay.textContent = formatTime(timeRemaining);
        
        // Change color when time is running out
        if (timeRemaining <= 60) {
            timerDisplay.style.color = '#ff4757';
            timerDisplay.style.animation = 'pulse 1s infinite';
        } else if (timeRemaining <= 300) {
            timerDisplay.style.color = '#ffa502';
        }
    }
}

/**
 * Start the countdown timer
 */
function startTimer() {
    updateTimer();
    
    timerInterval = setInterval(() => {
        timeRemaining--;
        updateTimer();
        
        if (timeRemaining <= 0) {
            clearInterval(timerInterval);
            autoSubmitExam();
        }
    }, 1000);
}

/**
 * Auto-submit exam when time expires
 */
function autoSubmitExam() {
    if (confirm('Time is up! Your exam will be submitted automatically.')) {
        submitExam();
    } else {
        submitExam(); // Submit anyway
    }
}

/**
 * Submit exam
 */
function submitExam() {
    // Prevent double submission
    if (document.getElementById('exam-form').dataset.submitting === 'true') {
        return;
    }
    
    document.getElementById('exam-form').dataset.submitting = 'true';
    
    // Collect all answers
    const form = document.getElementById('exam-form');
    const formData = new FormData(form);
    const answers = {};
    
    // Get all radio button values
    const questionCards = document.querySelectorAll('.question-card');
    questionCards.forEach(card => {
        const questionId = card.dataset.questionId;
        const selectedOption = form.querySelector(`input[name="question_${questionId}"]:checked`);
        if (selectedOption) {
            answers[questionId] = selectedOption.value;
        } else {
            // If no answer selected, mark as empty
            answers[questionId] = '';
        }
    });
    
    // Disable form
    form.querySelectorAll('input, button').forEach(el => {
        el.disabled = true;
    });
    
    // Show loading message
    const submitButton = form.querySelector('button[type="submit"]');
    if (submitButton) {
        submitButton.textContent = 'Submitting...';
    }
    
    // Submit to server
    fetch(`/student/exam/${examId}/take`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(answers)
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Redirect to result page
            window.location.href = `/student/result/${data.result_id}`;
        } else {
            alert('Error submitting exam: ' + (data.message || 'Unknown error'));
            // Re-enable form
            form.querySelectorAll('input, button').forEach(el => {
                el.disabled = false;
            });
            document.getElementById('exam-form').dataset.submitting = 'false';
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error submitting exam. Please try again.');
        // Re-enable form
        form.querySelectorAll('input, button').forEach(el => {
            el.disabled = false;
        });
        document.getElementById('exam-form').dataset.submitting = 'false';
    });
}

/**
 * Warn before leaving page
 */
function setupBeforeUnload() {
    window.addEventListener('beforeunload', (e) => {
        if (document.getElementById('exam-form').dataset.submitting !== 'true') {
            e.preventDefault();
            e.returnValue = 'Are you sure you want to leave? Your progress will be lost.';
            return e.returnValue;
        }
    });
}

/**
 * Initialize exam page
 */
document.addEventListener('DOMContentLoaded', () => {
    // Start timer
    startTimer();
    
    // Setup form submission
    const form = document.getElementById('exam-form');
    if (form) {
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            
            // Check if all questions are answered
            const questionCards = document.querySelectorAll('.question-card');
            let unansweredCount = 0;
            
            questionCards.forEach(card => {
                const questionId = card.dataset.questionId;
                const selectedOption = form.querySelector(`input[name="question_${questionId}"]:checked`);
                if (!selectedOption) {
                    unansweredCount++;
                }
            });
            
            if (unansweredCount > 0) {
                if (!confirm(`You have ${unansweredCount} unanswered question(s). Are you sure you want to submit?`)) {
                    return;
                }
            }
            
            submitExam();
        });
    }
    
    // Setup before unload warning
    setupBeforeUnload();
    
    // Add CSS animation for pulse
    if (!document.getElementById('timer-styles')) {
        const style = document.createElement('style');
        style.id = 'timer-styles';
        style.textContent = `
            @keyframes pulse {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.5; }
            }
        `;
        document.head.appendChild(style);
    }
});

