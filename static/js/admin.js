/**
 * Admin dashboard JavaScript functions
 */

/**
 * Delete an exam
 */
function deleteExam(examId) {
    if (!confirm('Are you sure you want to delete this exam? This will also delete all questions, responses, and results associated with it.')) {
        return;
    }
    
    fetch(`/admin/exam/${examId}/delete`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert('Exam deleted successfully');
            location.reload();
        } else {
            alert('Error deleting exam: ' + (data.message || 'Unknown error'));
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error deleting exam');
    });
}

/**
 * Delete a question
 */
function deleteQuestion(questionId) {
    if (!confirm('Are you sure you want to delete this question?')) {
        return;
    }
    
    fetch(`/admin/question/${questionId}/delete`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert('Question deleted successfully');
            location.reload();
        } else {
            alert('Error deleting question: ' + (data.message || 'Unknown error'));
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error deleting question');
    });
}

