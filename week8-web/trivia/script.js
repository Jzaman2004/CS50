// Handle multiple choice question buttons
document.querySelectorAll('.answer-btn').forEach(button => {
    button.addEventListener('click', function() {
        const isCorrect = this.dataset.answer === 'correct';
        const feedback1 = document.getElementById('feedback1');

        // Disable all buttons after selection
        document.querySelectorAll('.answer-btn').forEach(btn => {
            btn.disabled = true;
        });

        // Show feedback
        if (isCorrect) {
            this.classList.add('correct');
            feedback1.textContent = 'Correct!';
            feedback1.classList.add('correct');
        } else {
            this.classList.add('incorrect');
            feedback1.textContent = 'Incorrect';
            feedback1.classList.add('incorrect');
        }
    });
});

// Handle free response question submit
document.getElementById('submit-btn').addEventListener('click', function() {
    const userAnswer = document.getElementById('response').value.trim().toLowerCase();
    const correctAnswer = '1912';
    const feedback2 = document.getElementById('feedback2');
    const responseInput = document.getElementById('response');

    if (userAnswer === correctAnswer) {
        feedback2.textContent = 'Correct!';
        feedback2.classList.add('correct');
        responseInput.classList.add('correct');
    } else {
        feedback2.textContent = 'Incorrect';
        feedback2.classList.add('incorrect');
        responseInput.classList.add('incorrect');
    }

    // Disable submit button after submission
    this.disabled = true;
});
