class LearningApp {
    constructor() {
        this.currentPath = null;
        this.currentUnits = [];
        this.currentUnitIndex = 0;
        this.currentMCQs = [];
        this.currentMCQIndex = 0;
        this.userAnswers = [];
        this.completedUnits = new Set();
        this.unitScores = new Map();
        
        // Chat functionality
        this.chatOpen = true;
        this.chatMessages = [];
        this.isTyping = false;
        
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadLearningPaths();
        this.showWelcomeMessage();
    }

    showWelcomeMessage() {
        console.log('🎓 AI Learning Management System Initialized');
        console.log('💡 Ask for learning recommendations or select from available paths');
    }

    bindEvents() {
        // Ask for learning path
        document.getElementById('ask-btn').addEventListener('click', () => {
            this.askForLearningPath();
        });

        // Enter key for learning query
        document.getElementById('learning-query').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.askForLearningPath();
            }
        });

        // Unit navigation
        document.getElementById('prev-unit-btn').addEventListener('click', () => {
            this.goToPreviousUnit();
        });

        document.getElementById('next-unit-btn').addEventListener('click', () => {
            this.goToNextUnit();
        });

        document.getElementById('complete-unit-btn').addEventListener('click', () => {
            this.completeCurrentUnit();
        });

        // Modal events
        const completionModal = document.getElementById('completionModal');
        completionModal.addEventListener('hidden.bs.modal', () => {
            this.resetCourse();
        });

        // Chat functionality
        this.bindChatEvents();
    }

    bindChatEvents() {
        // Chat toggle
        document.getElementById('chat-toggle').addEventListener('click', () => {
            this.toggleChat();
        });

        // Chat header click to toggle
        document.getElementById('chat-header').addEventListener('click', () => {
            this.toggleChat();
        });

        // Chat FAB
        document.getElementById('chat-fab').addEventListener('click', () => {
            this.openChat();
        });

        // Send message
        document.getElementById('chat-send').addEventListener('click', () => {
            this.sendChatMessage();
        });

        // Enter key in chat
        document.getElementById('chat-input').addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendChatMessage();
            }
        });

        // Auto-resize chat input
        document.getElementById('chat-input').addEventListener('input', (e) => {
            this.autoResizeChatInput(e.target);
        });
    }

    showLoading() {
        document.getElementById('loading-spinner').classList.remove('d-none');
    }

    hideLoading() {
        document.getElementById('loading-spinner').classList.add('d-none');
    }

    showToast(message, type = 'info') {
        // Create toast notification
        const toastContainer = document.getElementById('toast-container') || this.createToastContainer();
        const toast = document.createElement('div');
        toast.className = `toast align-items-center text-white bg-${type} border-0`;
        toast.setAttribute('role', 'alert');
        toast.innerHTML = `
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        `;
        
        toastContainer.appendChild(toast);
        const bsToast = new bootstrap.Toast(toast);
        bsToast.show();
        
        // Remove toast after it's hidden
        toast.addEventListener('hidden.bs.toast', () => {
            toast.remove();
        });
    }

    createToastContainer() {
        const container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container position-fixed top-0 end-0 p-3';
        document.body.appendChild(container);
        return container;
    }

    async askForLearningPath() {
        const query = document.getElementById('learning-query').value.trim();
        if (!query) {
            this.showToast('Please enter what you would like to learn', 'warning');
            return;
        }

        this.showLoading();
        try {
            const response = await fetch('/api/ask-learning-path', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ query })
            });

            const data = await response.json();
            if (data.success) {
                this.showRecommendation(data.recommendation);
                this.showToast('Learning path recommendation generated!', 'success');
            } else {
                throw new Error(data.error || 'Failed to get recommendation');
            }
        } catch (error) {
            console.error('Error asking for learning path:', error);
            this.showToast('Error getting recommendation. Please try again.', 'danger');
        } finally {
            this.hideLoading();
        }
    }

    showRecommendation(recommendation) {
        const recommendationDiv = document.getElementById('learning-recommendation');
        const contentDiv = document.getElementById('recommendation-content');
        
        contentDiv.innerHTML = `<div class="recommendation-text">${this.formatRecommendation(recommendation)}</div>`;
        recommendationDiv.style.display = 'block';
        recommendationDiv.classList.add('fade-in');
        
        // Scroll to recommendation
        recommendationDiv.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }

    formatRecommendation(text) {
        // Format the AI recommendation text for better readability
        return text
            .replace(/\n\n/g, '</p><p>')
            .replace(/\n/g, '<br>')
            .replace(/^\s*/, '<p>')
            .replace(/\s*$/, '</p>')
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>');
    }

    async loadLearningPaths() {
        try {
            const response = await fetch('/api/learning-paths');
            const data = await response.json();
            
            if (data.success) {
                this.renderLearningPaths(data.data);
            } else {
                throw new Error('Failed to load learning paths');
            }
        } catch (error) {
            console.error('Error loading learning paths:', error);
            this.showToast('Error loading learning paths', 'danger');
            // Show sample data for demo
            this.renderSamplePaths();
        }
    }

    renderSamplePaths() {
        // Sample data for demonstration when database is not connected
        const samplePaths = [
            {
                id: 1,
                title: 'Python Programming Basics',
                description: 'Learn the fundamentals of Python programming language',
                difficulty_level: 'Beginner',
                estimated_duration: '4 weeks'
            },
            {
                id: 2,
                title: 'Web Development with Flask',
                description: 'Build web applications using Flask framework',
                difficulty_level: 'Intermediate',
                estimated_duration: '6 weeks'
            },
            {
                id: 3,
                title: 'Machine Learning Fundamentals',
                description: 'Introduction to ML concepts and algorithms',
                difficulty_level: 'Advanced',
                estimated_duration: '8 weeks'
            }
        ];
        this.renderLearningPaths(samplePaths);
    }

    renderLearningPaths(paths) {
        const container = document.getElementById('learning-paths');
        container.innerHTML = '';

        if (paths.length === 0) {
            container.innerHTML = '<div class="col-12"><p class="text-muted text-center">No learning paths available</p></div>';
            return;
        }

        paths.forEach(path => {
            const pathCard = document.createElement('div');
            pathCard.className = 'col-md-6 col-lg-4 mb-3';
            pathCard.innerHTML = `
                <div class="card learning-path-card h-100" data-path-id="${path.id}">
                    <div class="card-body d-flex flex-column">
                        <h6 class="card-title">${path.title}</h6>
                        <p class="card-text text-muted small flex-grow-1">${path.description}</p>
                        <div class="d-flex justify-content-between align-items-center mt-auto">
                            <span class="badge difficulty-${path.difficulty_level.toLowerCase()}">${path.difficulty_level}</span>
                            <small class="text-muted">
                                <i class="fas fa-clock me-1"></i>${path.estimated_duration}
                            </small>
                        </div>
                    </div>
                </div>
            `;
            
            const cardElement = pathCard.querySelector('.learning-path-card');
            cardElement.addEventListener('click', () => {
                this.selectLearningPath(path, cardElement);
            });
            
            container.appendChild(pathCard);
        });
    }

    async selectLearningPath(path, cardElement) {
        this.currentPath = path;
        
        // Update UI to show selection
        document.querySelectorAll('.learning-path-card').forEach(card => {
            card.classList.remove('selected');
        });
        cardElement.classList.add('selected');
        cardElement.classList.add('pulse');

        this.showToast(`Selected: ${path.title}`, 'success');

        // Load units for this path
        await this.loadUnits(path.id);
        
        // Show learning session
        this.showLearningSession();
    }

    async loadUnits(pathId) {
        try {
            const response = await fetch(`/api/learning-paths/${pathId}/units`);
            const data = await response.json();
            
            if (data.success && data.data.length > 0) {
                this.currentUnits = data.data;
                this.currentUnitIndex = 0;
                this.renderUnitNavigation();
                this.loadCurrentUnit();
            } else {
                // Load sample units for demo
                this.loadSampleUnits(pathId);
            }
        } catch (error) {
            console.error('Error loading units:', error);
            this.loadSampleUnits(pathId);
        }
    }

    loadSampleUnits(pathId) {
        // Sample units for demonstration
        const sampleUnits = [
            {
                id: 1,
                title: 'Introduction to Programming',
                content: `<h4>Welcome to Programming!</h4>
                         <p>Programming is the process of creating a set of instructions that tell a computer how to perform a task. Programming can be done using a variety of computer programming languages.</p>
                         <p>In this unit, you'll learn the basic concepts that form the foundation of all programming languages.</p>
                         <h5>Key Concepts:</h5>
                         <ul>
                           <li>What is programming?</li>
                           <li>Programming languages overview</li>
                           <li>Basic programming concepts</li>
                           <li>Setting up your development environment</li>
                         </ul>`,
                learning_objectives: ['Understand what programming is', 'Learn about different programming languages', 'Set up development environment'],
                order_index: 1
            },
            {
                id: 2,
                title: 'Variables and Data Types',
                content: `<h4>Understanding Variables and Data Types</h4>
                         <p>Variables are containers for storing data values. Every variable has a data type that determines what kind of data it can hold.</p>
                         <pre><code>name = "John"        # String
age = 25             # Integer
height = 5.9         # Float
is_student = True    # Boolean</code></pre>
                         <p>Understanding data types is crucial for effective programming as it helps you choose the right type for your data.</p>`,
                learning_objectives: ['Learn about variables', 'Understand different data types', 'Practice variable declaration'],
                order_index: 2
            },
            {
                id: 3,
                title: 'Control Structures',
                content: `<h4>Control Flow in Programming</h4>
                         <p>Control structures allow you to control the flow of execution in your programs. They include conditionals and loops.</p>
                         <h5>Conditional Statements:</h5>
                         <pre><code>if age >= 18:
    print("You are an adult")
else:
    print("You are a minor")</code></pre>
                         <h5>Loops:</h5>
                         <pre><code>for i in range(5):
    print(f"Number: {i}")</code></pre>`,
                learning_objectives: ['Master if-else statements', 'Understand loops', 'Practice control flow'],
                order_index: 3
            }
        ];

        this.currentUnits = sampleUnits;
        this.currentUnitIndex = 0;
        this.renderUnitNavigation();
        this.loadCurrentUnit();
    }

    showLearningSession() {
        document.getElementById('current-path-title').textContent = this.currentPath.title;
        const sessionElement = document.getElementById('learning-session');
        sessionElement.style.display = 'block';
        sessionElement.classList.add('fade-in');
        
        // Scroll to learning session
        sessionElement.scrollIntoView({ 
            behavior: 'smooth',
            block: 'start'
        });
    }

    renderUnitNavigation() {
        const container = document.getElementById('unit-tabs');
        container.innerHTML = '';

        this.currentUnits.forEach((unit, index) => {
            const tab = document.createElement('a');
            tab.className = `nav-link unit-tab ${index === this.currentUnitIndex ? 'active' : ''}`;
            tab.href = '#';
            tab.textContent = `Unit ${index + 1}`;
            tab.dataset.unitIndex = index;
            tab.title = unit.title;
            
            if (this.completedUnits.has(unit.id)) {
                tab.classList.add('completed');
            }
            
            tab.addEventListener('click', (e) => {
                e.preventDefault();
                if (index <= this.currentUnitIndex || this.completedUnits.has(unit.id)) {
                    this.goToUnit(index);
                } else {
                    this.showToast('Complete previous units first', 'warning');
                }
            });
            
            container.appendChild(tab);
        });

        this.updateProgress();
    }

    updateProgress() {
        const progress = (this.completedUnits.size / this.currentUnits.length) * 100;
        const progressBar = document.getElementById('unit-progress');
        const progressText = document.getElementById('progress-percentage');
        
        progressBar.style.width = `${progress}%`;
        progressText.textContent = `${Math.round(progress)}%`;
        
        // Update progress bar color based on completion
        progressBar.className = 'progress-bar';
        if (progress === 100) {
            progressBar.classList.add('bg-success');
        } else if (progress >= 50) {
            progressBar.classList.add('bg-info');
        } else {
            progressBar.classList.add('bg-primary');
        }
    }

    async loadCurrentUnit() {
        const unit = this.currentUnits[this.currentUnitIndex];
        if (!unit) return;

        // Update unit content with fade effect
        const contentElement = document.getElementById('unit-content');
        contentElement.classList.add('loading');

        // Update unit details
        document.getElementById('unit-title').textContent = unit.title;
        document.getElementById('unit-text').innerHTML = unit.content;
        
        // Update learning objectives
        const objectivesList = document.getElementById('objectives-list');
        objectivesList.innerHTML = '';
        
        if (unit.learning_objectives) {
            const objectives = Array.isArray(unit.learning_objectives) 
                ? unit.learning_objectives 
                : unit.learning_objectives.split('\n').filter(obj => obj.trim());
                
            objectives.forEach(objective => {
                const li = document.createElement('li');
                li.textContent = objective.trim();
                objectivesList.appendChild(li);
            });
        }

        // Load MCQs for this unit
        await this.loadMCQs(unit.id);
        
        // Update navigation buttons
        this.updateNavigationButtons();
        
        // Remove loading state
        setTimeout(() => {
            contentElement.classList.remove('loading');
            contentElement.classList.add('fade-in');
        }, 300);
    }

    async loadMCQs(unitId) {
        try {
            const response = await fetch(`/api/units/${unitId}/mcqs`);
            const data = await response.json();
            
            if (data.success && data.data.length > 0) {
                this.currentMCQs = data.data;
            } else {
                // Load sample MCQs
                this.loadSampleMCQs(unitId);
            }
            
            this.currentMCQIndex = 0;
            this.userAnswers = [];
            this.renderMCQs();
        } catch (error) {
            console.error('Error loading MCQs:', error);
            this.loadSampleMCQs(unitId);
            this.renderMCQs();
        }
    }

    loadSampleMCQs(unitId) {
        // Sample MCQs for demonstration
        const sampleMCQs = [
            {
                id: 1,
                question: "What is the main purpose of variables in programming?",
                options: [
                    "To make code look pretty",
                    "To store and manipulate data",
                    "To slow down the program",
                    "To confuse other programmers"
                ],
                correct_answer: 1,
                explanation: "Variables are fundamental containers that allow us to store, access, and manipulate data throughout our programs."
            },
            {
                id: 2,
                question: "Which of the following is a valid way to name a variable?",
                options: [
                    "2variable",
                    "variable-name",
                    "variable_name",
                    "variable name"
                ],
                correct_answer: 2,
                explanation: "Variable names should start with a letter or underscore, and can contain letters, numbers, and underscores. Spaces and hyphens are not allowed."
            }
        ];
        
        this.currentMCQs = sampleMCQs;
    }

    renderMCQs() {
        const container = document.getElementById('mcq-container');
        container.innerHTML = '';

        if (this.currentMCQs.length === 0) {
            container.innerHTML = '<p class="text-muted">No questions available for this unit. You can proceed to the next unit.</p>';
            document.getElementById('mcq-section').style.display = 'block';
            return;
        }

        this.currentMCQs.forEach((mcq, index) => {
            const mcqDiv = document.createElement('div');
            mcqDiv.className = 'mcq-item mb-4';
            mcqDiv.innerHTML = `
                <h6><i class="fas fa-question-circle me-2 text-primary"></i>Question ${index + 1}: ${mcq.question}</h6>
                <div class="mcq-options" data-mcq-index="${index}">
                    ${mcq.options.map((option, optionIndex) => `
                        <div class="mcq-option" data-option="${optionIndex}" tabindex="0">
                            <strong>${String.fromCharCode(65 + optionIndex)})</strong> ${option}
                        </div>
                    `).join('')}
                </div>
                <div class="feedback-section" id="feedback-${index}" style="display: none;">
                    <div class="feedback-content"></div>
                </div>
            `;
            
            // Bind option click events
            mcqDiv.querySelectorAll('.mcq-option').forEach(option => {
                option.addEventListener('click', (e) => {
                    this.selectMCQOption(index, parseInt(e.currentTarget.dataset.option), mcq);
                });
                
                // Keyboard support
                option.addEventListener('keypress', (e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                        e.preventDefault();
                        this.selectMCQOption(index, parseInt(e.currentTarget.dataset.option), mcq);
                    }
                });
            });
            
            container.appendChild(mcqDiv);
        });

        document.getElementById('mcq-section').style.display = 'block';
        document.getElementById('mcq-section').classList.add('fade-in');
    }

    async selectMCQOption(mcqIndex, selectedOption, mcq) {
        // Prevent multiple selections for the same question
        if (this.userAnswers[mcqIndex] !== undefined) {
            return;
        }

        // Update UI to show selection
        const optionsContainer = document.querySelector(`[data-mcq-index="${mcqIndex}"]`);
        optionsContainer.querySelectorAll('.mcq-option').forEach(opt => {
            opt.classList.remove('selected');
            opt.style.pointerEvents = 'none'; // Disable further clicks
        });
        
        const selectedElement = optionsContainer.querySelector(`[data-option="${selectedOption}"]`);
        selectedElement.classList.add('selected');
        
        // Store answer
        this.userAnswers[mcqIndex] = selectedOption;
        
        // Get feedback from API
        await this.getMCQFeedback(mcqIndex, mcq, selectedOption);
        
        // Check if all questions are answered
        this.checkAllQuestionsAnswered();
    }

    checkAllQuestionsAnswered() {
        if (this.userAnswers.length === this.currentMCQs.length && 
            this.userAnswers.every(answer => answer !== undefined)) {
            
            const completeBtn = document.getElementById('complete-unit-btn');
            completeBtn.classList.add('pulse');
            this.showToast('All questions answered! You can now complete the unit.', 'success');
        }
    }

    async getMCQFeedback(mcqIndex, mcq, selectedOption) {
        try {
            const response = await fetch('/api/mcq/feedback', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    question: mcq.question,
                    user_answer: selectedOption,
                    correct_answer: mcq.correct_answer,
                    explanation: mcq.explanation
                })
            });

            const data = await response.json();
            if (data.success) {
                this.showMCQFeedback(mcqIndex, data.feedback, data.is_correct, mcq.correct_answer);
            } else {
                // Fallback to basic feedback
                this.showBasicFeedback(mcqIndex, selectedOption === mcq.correct_answer, mcq.explanation);
            }
        } catch (error) {
            console.error('Error getting MCQ feedback:', error);
            this.showBasicFeedback(mcqIndex, selectedOption === mcq.correct_answer, mcq.explanation);
        }
    }

    showBasicFeedback(mcqIndex, isCorrect, explanation) {
        const feedback = isCorrect 
            ? `Correct! ${explanation}`
            : `Incorrect. ${explanation}`;
        this.showMCQFeedback(mcqIndex, feedback, isCorrect);
    }

    showMCQFeedback(mcqIndex, feedback, isCorrect, correctAnswer = null) {
        const feedbackDiv = document.getElementById(`feedback-${mcqIndex}`);
        const contentDiv = feedbackDiv.querySelector('.feedback-content');
        
        // Highlight correct answer if the user was wrong
        if (!isCorrect && correctAnswer !== null) {
            const optionsContainer = document.querySelector(`[data-mcq-index="${mcqIndex}"]`);
            const correctOption = optionsContainer.querySelector(`[data-option="${correctAnswer}"]`);
            correctOption.classList.add('correct');
            
            const selectedOption = optionsContainer.querySelector('.selected');
            if (selectedOption) {
                selectedOption.classList.add('incorrect');
            }
        } else if (isCorrect) {
            const optionsContainer = document.querySelector(`[data-mcq-index="${mcqIndex}"]`);
            const selectedOption = optionsContainer.querySelector('.selected');
            if (selectedOption) {
                selectedOption.classList.add('correct');
            }
        }
        
        feedbackDiv.className = `feedback-section ${isCorrect ? 'correct' : 'incorrect'}`;
        contentDiv.innerHTML = `
            <div class="d-flex align-items-center mb-2">
                <i class="fas ${isCorrect ? 'fa-check-circle text-success' : 'fa-times-circle text-danger'} me-2"></i>
                <strong>${isCorrect ? 'Correct!' : 'Incorrect'}</strong>
            </div>
            <div>${feedback}</div>
        `;
        
        feedbackDiv.style.display = 'block';
        feedbackDiv.classList.add('fade-in');
        
        // Scroll to feedback
        feedbackDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    updateNavigationButtons() {
        const prevBtn = document.getElementById('prev-unit-btn');
        const nextBtn = document.getElementById('next-unit-btn');
        const completeBtn = document.getElementById('complete-unit-btn');
        
        prevBtn.style.display = this.currentUnitIndex > 0 ? 'block' : 'none';
        
        const isLastUnit = this.currentUnitIndex === this.currentUnits.length - 1;
        const currentUnit = this.currentUnits[this.currentUnitIndex];
        const isUnitCompleted = this.completedUnits.has(currentUnit.id);
        
        if (isUnitCompleted) {
            completeBtn.style.display = 'none';
            nextBtn.style.display = isLastUnit ? 'none' : 'block';
            nextBtn.innerHTML = isLastUnit 
                ? '<i class="fas fa-trophy me-2"></i>Complete Course'
                : 'Next Unit <i class="fas fa-chevron-right ms-2"></i>';
        } else {
            completeBtn.style.display = 'block';
            nextBtn.style.display = 'none';
            
            // Update complete button text based on last unit
            if (isLastUnit) {
                completeBtn.innerHTML = '<i class="fas fa-trophy me-2"></i>Complete Course';
            } else {
                completeBtn.innerHTML = 'Complete Unit & Continue <i class="fas fa-chevron-right ms-2"></i>';
            }
        }
    }

    goToUnit(unitIndex) {
        if (unitIndex < 0 || unitIndex >= this.currentUnits.length) return;
        
        this.currentUnitIndex = unitIndex;
        this.renderUnitNavigation();
        this.loadCurrentUnit();
    }

    goToPreviousUnit() {
        if (this.currentUnitIndex > 0) {
            this.goToUnit(this.currentUnitIndex - 1);
        }
    }

    goToNextUnit() {
        if (this.currentUnitIndex < this.currentUnits.length - 1) {
            this.goToUnit(this.currentUnitIndex + 1);
        } else {
            this.completeCourse();
        }
    }

    async completeCurrentUnit() {
        const unit = this.currentUnits[this.currentUnitIndex];
        
        // Check if all MCQs are answered
        if (this.currentMCQs.length > 0 && this.userAnswers.length < this.currentMCQs.length) {
            this.showToast('Please answer all questions before completing the unit', 'warning');
            return;
        }
        
        const score = this.calculateUnitScore();
        this.unitScores.set(unit.id, score);
        
        try {
            const response = await fetch('/api/unit/completion', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    unit_id: unit.id,
                    score: score,
                    user_id: 'demo_user' // Replace with actual user management
                })
            });

            // Mark as completed regardless of API response for demo purposes
            this.completedUnits.add(unit.id);
            this.renderUnitNavigation();
            this.updateNavigationButtons();
            
            const isLastUnit = this.currentUnitIndex === this.currentUnits.length - 1;
            
            if (isLastUnit) {
                this.completeCourse();
            } else {
                this.showToast(`Unit completed with ${score}% score!`, 'success');
                // Auto-advance to next unit after a short delay
                setTimeout(() => {
                    this.goToNextUnit();
                }, 1500);
            }
        } catch (error) {
            console.error('Error completing unit:', error);
            // Continue with local completion for demo
            this.completedUnits.add(unit.id);
            this.renderUnitNavigation();
            this.updateNavigationButtons();
            
            if (this.currentUnitIndex === this.currentUnits.length - 1) {
                this.completeCourse();
            } else {
                this.goToNextUnit();
            }
        }
    }

    calculateUnitScore() {
        if (this.currentMCQs.length === 0) return 100;
        
        let correctAnswers = 0;
        this.currentMCQs.forEach((mcq, index) => {
            if (this.userAnswers[index] === mcq.correct_answer) {
                correctAnswers++;
            }
        });
        
        return Math.round((correctAnswers / this.currentMCQs.length) * 100);
    }

    completeCourse() {
        const totalScore = this.calculateTotalScore();
        const modal = new bootstrap.Modal(document.getElementById('completionModal'));
        
        document.getElementById('completion-message').textContent = 
            `You have successfully completed "${this.currentPath.title}"! Great job on your learning journey.`;
        document.getElementById('final-score').innerHTML = 
            `<strong><i class="fas fa-star me-2"></i>Overall Score: ${totalScore}%</strong>`;
        
        modal.show();
        
        // Celebration effect
        this.showCelebration();
        this.showToast('🎉 Congratulations on completing the course!', 'success');
    }

    showCelebration() {
        // Simple celebration animation
        const celebration = document.createElement('div');
        celebration.innerHTML = '🎉🎊🎉🎊🎉';
        celebration.style.cssText = `
            position: fixed;
            top: 20px;
            left: 50%;
            transform: translateX(-50%);
            font-size: 2rem;
            z-index: 10000;
            animation: celebration 3s ease-out forwards;
        `;
        
        document.body.appendChild(celebration);
        
        setTimeout(() => {
            celebration.remove();
        }, 3000);
    }

    calculateTotalScore() {
        if (this.unitScores.size === 0) return 85; // Default score for demo
        
        let totalScore = 0;
        for (const score of this.unitScores.values()) {
            totalScore += score;
        }
        
        return Math.round(totalScore / this.unitScores.size);
    }

    resetCourse() {
        this.currentPath = null;
        this.currentUnits = [];
        this.currentUnitIndex = 0;
        this.completedUnits.clear();
        this.unitScores.clear();
        this.userAnswers = [];
        
        document.getElementById('learning-session').style.display = 'none';
        document.getElementById('learning-query').value = '';
        document.getElementById('learning-recommendation').style.display = 'none';
        
        // Remove selection from learning path cards
        document.querySelectorAll('.learning-path-card').forEach(card => {
            card.classList.remove('selected', 'pulse');
        });
        
        // Reset progress
        document.getElementById('progress-percentage').textContent = '0%';
        document.getElementById('unit-progress').style.width = '0%';
        
        this.showToast('Ready for a new learning adventure!', 'info');
    }

    // Chat functionality methods
    toggleChat() {
        const chatContainer = document.getElementById('chat-container');
        const chatBody = document.getElementById('chat-body');
        const chatFab = document.getElementById('chat-fab');
        const toggleIcon = document.getElementById('chat-toggle-icon');
        
        if (this.chatOpen) {
            // Close chat
            chatBody.classList.add('collapsed');
            chatContainer.classList.add('minimized');
            chatFab.classList.add('show');
            toggleIcon.classList.remove('fa-chevron-down');
            toggleIcon.classList.add('fa-chevron-up');
            this.chatOpen = false;
        } else {
            // Open chat
            this.openChat();
        }
    }

    openChat() {
        const chatContainer = document.getElementById('chat-container');
        const chatBody = document.getElementById('chat-body');
        const chatFab = document.getElementById('chat-fab');
        const toggleIcon = document.getElementById('chat-toggle-icon');
        const notification = document.getElementById('chat-notification');
        
        chatBody.classList.remove('collapsed');
        chatContainer.classList.remove('minimized');
        chatFab.classList.remove('show');
        toggleIcon.classList.remove('fa-chevron-up');
        toggleIcon.classList.add('fa-chevron-down');
        notification.style.display = 'none';
        this.chatOpen = true;
        
        // Focus on input
        document.getElementById('chat-input').focus();
    }

    async sendChatMessage() {
        const input = document.getElementById('chat-input');
        const message = input.value.trim();
        
        if (!message || this.isTyping) return;
        
        // Add user message
        this.addChatMessage(message, 'user');
        input.value = '';
        
        // Show typing indicator
        this.showTypingIndicator();
        
        try {
            // Get context based on current learning state
            const context = this.getCurrentLearningContext();
            
            // Send to chat API
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    context: context
                })
            });

            const data = await response.json();
            
            if (data.success) {
                // Add bot response
                this.addChatMessage(data.response, 'bot');
                
                // Add quick actions if provided
                if (data.quickActions) {
                    this.addQuickActions(data.quickActions);
                }
            } else {
                this.addChatMessage('I apologize, but I\'m having trouble responding right now. Please try again.', 'bot');
            }
        } catch (error) {
            console.error('Chat error:', error);
            this.addChatMessage('I\'m experiencing some technical difficulties. Please try again later.', 'bot');
        } finally {
            this.hideTypingIndicator();
        }
    }

    addChatMessage(content, sender) {
        const messagesContainer = document.getElementById('chat-messages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        if (sender === 'bot') {
            messageDiv.innerHTML = `
                <div class="message-avatar">
                    <i class="fas fa-robot"></i>
                </div>
                <div class="message-content">
                    ${this.formatChatMessage(content)}
                </div>
            `;
        } else {
            messageDiv.innerHTML = `
                <div class="message-avatar"></div>
                <div class="message-content">
                    ${this.formatChatMessage(content)}
                </div>
            `;
        }
        
        messagesContainer.appendChild(messageDiv);
        this.scrollChatToBottom();
        
        // Store message
        this.chatMessages.push({ content, sender, timestamp: Date.now() });
    }

    formatChatMessage(content) {
        // Convert markdown-like formatting to HTML
        return content
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/\n\n/g, '</p><p>')
            .replace(/\n/g, '<br>')
            .replace(/^/, '<p>')
            .replace(/$/, '</p>');
    }

    addQuickActions(actions) {
        const messagesContainer = document.getElementById('chat-messages');
        const lastMessage = messagesContainer.lastElementChild;
        
        if (lastMessage && lastMessage.classList.contains('bot-message')) {
            const quickActionsDiv = document.createElement('div');
            quickActionsDiv.className = 'quick-actions';
            
            actions.forEach(action => {
                const button = document.createElement('button');
                button.className = 'quick-action';
                button.textContent = action.text;
                button.addEventListener('click', () => {
                    this.handleQuickAction(action);
                });
                quickActionsDiv.appendChild(button);
            });
            
            lastMessage.querySelector('.message-content').appendChild(quickActionsDiv);
        }
    }

    handleQuickAction(action) {
        switch (action.type) {
            case 'explain':
                document.getElementById('chat-input').value = `Can you explain ${action.topic} in more detail?`;
                this.sendChatMessage();
                break;
            case 'example':
                document.getElementById('chat-input').value = `Can you give me an example of ${action.topic}?`;
                this.sendChatMessage();
                break;
            case 'next':
                if (this.currentUnitIndex < this.currentUnits.length - 1) {
                    this.goToNextUnit();
                }
                break;
            case 'tips':
                document.getElementById('chat-input').value = 'Can you give me some study tips?';
                this.sendChatMessage();
                break;
            default:
                // Send the action text as a message
                document.getElementById('chat-input').value = action.text;
                this.sendChatMessage();
        }
    }

    showTypingIndicator() {
        if (this.isTyping) return;
        
        this.isTyping = true;
        const messagesContainer = document.getElementById('chat-messages');
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message bot-message';
        typingDiv.id = 'typing-indicator-message';
        typingDiv.innerHTML = `
            <div class="message-avatar">
                <i class="fas fa-robot"></i>
            </div>
            <div class="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
            </div>
        `;
        
        messagesContainer.appendChild(typingDiv);
        this.scrollChatToBottom();
    }

    hideTypingIndicator() {
        this.isTyping = false;
        const typingIndicator = document.getElementById('typing-indicator-message');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }

    scrollChatToBottom() {
        const messagesContainer = document.getElementById('chat-messages');
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    autoResizeChatInput(textarea) {
        textarea.style.height = 'auto';
        textarea.style.height = textarea.scrollHeight + 'px';
    }

    getCurrentLearningContext() {
        const context = {
            currentPath: this.currentPath?.title || null,
            currentUnit: this.currentUnits[this.currentUnitIndex]?.title || null,
            unitContent: this.currentUnits[this.currentUnitIndex]?.learning_objectives || null,
            completedUnits: Array.from(this.completedUnits),
            progress: (this.completedUnits.size / Math.max(this.currentUnits.length, 1)) * 100
        };
        
        return context;
    }

    notifyChatMessage() {
        if (!this.chatOpen) {
            const notification = document.getElementById('chat-notification');
            const currentCount = parseInt(notification.textContent) || 0;
            notification.textContent = currentCount + 1;
            notification.style.display = 'flex';
        }
    }
}

// Add CSS for celebration animation
const celebrationCSS = `
@keyframes celebration {
    0% { transform: translateX(-50%) translateY(0) scale(1); opacity: 1; }
    50% { transform: translateX(-50%) translateY(-20px) scale(1.2); opacity: 1; }
    100% { transform: translateX(-50%) translateY(-100px) scale(0.8); opacity: 0; }
}
`;

const style = document.createElement('style');
style.textContent = celebrationCSS;
document.head.appendChild(style);

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.learningApp = new LearningApp();
});

// Add some helpful debugging functions for development
window.learningAppDebug = {
    getCurrentPath: () => window.learningApp?.currentPath,
    getCompletedUnits: () => window.learningApp?.completedUnits,
    getUnitScores: () => window.learningApp?.unitScores,
    forceCompleteUnit: () => window.learningApp?.completeCurrentUnit(),
    resetApp: () => window.learningApp?.resetCourse()
};

console.log('🎓 Learning App Debug functions available: window.learningAppDebug');
