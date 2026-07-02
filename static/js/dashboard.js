// Dashboard JavaScript
document.addEventListener('DOMContentLoaded', () => {
    // Navigation
    const navItems = document.querySelectorAll('.nav-item[data-section]');
    const contentSections = document.querySelectorAll('.content-section');

    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            
            // Remove active class from all items
            navItems.forEach(nav => nav.classList.remove('active'));
            contentSections.forEach(section => section.classList.remove('active'));
            
            // Add active class to clicked item
            item.classList.add('active');
            
            // Show corresponding section
            const sectionId = item.getAttribute('data-section');
            const targetSection = document.getElementById(`${sectionId}-section`);
            if (targetSection) {
                targetSection.classList.add('active');
            }
        });
    });

    // Voice Assistant
    const micButton = document.getElementById('mic-button');
    const voiceStatus = document.getElementById('voice-status');
    const conversation = document.getElementById('conversation');
    let isListening = false;

    if (micButton) {
        micButton.addEventListener('click', async () => {
            if (!isListening) {
                isListening = true;
                micButton.classList.add('listening');
                voiceStatus.textContent = 'Listening...';
                
                try {
                    // Use Web Speech API for voice recognition
                    const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
                    recognition.lang = 'en-US';
                    recognition.continuous = false;
                    recognition.interimResults = false;

                    recognition.onresult = async (event) => {
                        const transcript = event.results[0][0].transcript;
                        addMessage('user', transcript);
                        await processCommand(transcript);
                    };

                    recognition.onerror = (event) => {
                        console.error('Speech recognition error:', event.error);
                        voiceStatus.textContent = 'Error: ' + event.error;
                        isListening = false;
                        micButton.classList.remove('listening');
                    };

                    recognition.onend = () => {
                        isListening = false;
                        micButton.classList.remove('listening');
                        voiceStatus.textContent = 'Click to speak';
                    };

                    recognition.start();
                } catch (error) {
                    console.error('Speech recognition not supported:', error);
                    voiceStatus.textContent = 'Speech recognition not supported in this browser';
                    isListening = false;
                    micButton.classList.remove('listening');
                }
            }
        });
    }

    // Quick commands
    const cmdButtons = document.querySelectorAll('.cmd-btn');
    cmdButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const command = btn.getAttribute('data-command');
            addMessage('user', command);
            processCommand(command);
        });
    });

    // Add message to conversation
    function addMessage(type, text) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}`;
        messageDiv.innerHTML = `
            <i class="fas fa-${type === 'user' ? 'user' : 'robot'}"></i>
            <span>${text}</span>
        `;
        conversation.appendChild(messageDiv);
        conversation.scrollTop = conversation.scrollHeight;
    }

    // Process voice command
    async function processCommand(command) {
        try {
            const response = await fetch('/api/voice/command', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ command })
            });

            const result = await response.json();
            
            if (result.success) {
                addMessage('system', result.response);
                
                // Text-to-speech
                if (result.response) {
                    await speakResponse(result.response);
                }
            } else {
                addMessage('system', result.message || 'Sorry, I couldn\'t process that command.');
            }
        } catch (error) {
            console.error('Error processing command:', error);
            addMessage('system', 'Sorry, there was an error processing your command.');
        }
    }

    // Text-to-speech using Web Speech API
    function speakResponse(text) {
        if ('speechSynthesis' in window) {
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.rate = 1;
            utterance.pitch = 1;
            utterance.volume = 1;
            window.speechSynthesis.speak(utterance);
        }
    }

    // Notes functionality
    const addNoteBtn = document.getElementById('add-note-btn');
    const modal = document.getElementById('modal');
    const modalForm = document.getElementById('modal-form');
    const modalTitle = document.getElementById('modal-title');
    let currentModalType = '';

    if (addNoteBtn) {
        addNoteBtn.addEventListener('click', () => {
            currentModalType = 'note';
            modalTitle.textContent = 'Add Note';
            document.getElementById('modal-priority-group').style.display = 'none';
            document.getElementById('modal-reminder-time-group').style.display = 'none';
            modal.classList.add('active');
        });
    }

    // Tasks functionality
    const addTaskBtn = document.getElementById('add-task-btn');
    if (addTaskBtn) {
        addTaskBtn.addEventListener('click', () => {
            currentModalType = 'task';
            modalTitle.textContent = 'Add Task';
            document.getElementById('modal-priority-group').style.display = 'block';
            document.getElementById('modal-reminder-time-group').style.display = 'none';
            modal.classList.add('active');
        });
    }

    // Reminders functionality
    const addReminderBtn = document.getElementById('add-reminder-btn');
    if (addReminderBtn) {
        addReminderBtn.addEventListener('click', () => {
            currentModalType = 'reminder';
            modalTitle.textContent = 'Add Reminder';
            document.getElementById('modal-priority-group').style.display = 'none';
            document.getElementById('modal-reminder-time-group').style.display = 'block';
            modal.classList.add('active');
        });
    }

    // Modal close
    const modalClose = document.querySelector('.modal-close');
    if (modalClose) {
        modalClose.addEventListener('click', () => {
            modal.classList.remove('active');
            modalForm.reset();
        });
    }

    // Modal form submission
    if (modalForm) {
        modalForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const title = document.getElementById('modal-title-input').value;
            const description = document.getElementById('modal-description-input').value;
            
            let endpoint = '';
            let data = { title, description };
            
            if (currentModalType === 'note') {
                endpoint = '/api/notes';
            } else if (currentModalType === 'task') {
                endpoint = '/api/tasks';
                data.priority = document.getElementById('modal-priority-input').value;
            } else if (currentModalType === 'reminder') {
                endpoint = '/api/reminders';
                data.reminder_time = document.getElementById('modal-reminder-time-input').value;
            }
            
            try {
                const response = await fetch(endpoint, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                });
                
                if (response.ok) {
                    modal.classList.remove('active');
                    modalForm.reset();
                    // Refresh the current section
                    location.reload();
                }
            } catch (error) {
                console.error('Error saving item:', error);
            }
        });
    }

    // Delete note
    document.querySelectorAll('.delete-note-btn').forEach(btn => {
        btn.addEventListener('click', async () => {
            const noteId = btn.getAttribute('data-note-id');
            if (confirm('Are you sure you want to delete this note?')) {
                await fetch(`/api/notes/${noteId}`, { method: 'DELETE' });
                location.reload();
            }
        });
    });

    // Delete task
    document.querySelectorAll('.delete-task-btn').forEach(btn => {
        btn.addEventListener('click', async () => {
            const taskId = btn.getAttribute('data-task-id');
            if (confirm('Are you sure you want to delete this task?')) {
                await fetch(`/api/tasks/${taskId}`, { method: 'DELETE' });
                location.reload();
            }
        });
    });

    // Delete reminder
    document.querySelectorAll('.delete-reminder-btn').forEach(btn => {
        btn.addEventListener('click', async () => {
            const reminderId = btn.getAttribute('data-reminder-id');
            if (confirm('Are you sure you want to delete this reminder?')) {
                await fetch(`/api/reminders/${reminderId}`, { method: 'DELETE' });
                location.reload();
            }
        });
    });

    // Task checkbox
    document.querySelectorAll('.task-checkbox').forEach(checkbox => {
        checkbox.addEventListener('change', async () => {
            const taskId = checkbox.getAttribute('data-task-id');
            await fetch(`/api/tasks/${taskId}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ is_completed: checkbox.checked })
            });
        });
    });

    // Reminder checkbox
    document.querySelectorAll('.reminder-checkbox').forEach(checkbox => {
        checkbox.addEventListener('change', async () => {
            const reminderId = checkbox.getAttribute('data-reminder-id');
            await fetch(`/api/reminders/${reminderId}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ is_completed: checkbox.checked })
            });
        });
    });

    // Load analytics
    loadAnalytics();
});

// Load analytics data
async function loadAnalytics() {
    try {
        const response = await fetch('/api/analytics');
        const data = await response.json();
        
        if (data.success) {
            const analytics = data.analytics;
            
            document.getElementById('total-commands').textContent = analytics.total_commands;
            document.getElementById('success-rate').textContent = analytics.success_rate.toFixed(1) + '%';
            document.getElementById('total-notes').textContent = analytics.total_notes;
            document.getElementById('total-tasks').textContent = analytics.total_tasks;
            
            // Create intent distribution chart
            createIntentChart(analytics.intent_distribution);
        }
    } catch (error) {
        console.error('Error loading analytics:', error);
    }
}

// Create intent distribution chart
function createIntentChart(intentDistribution) {
    const ctx = document.getElementById('intentChart');
    if (!ctx) return;
    
    const labels = Object.keys(intentDistribution);
    const data = Object.values(intentDistribution);
    
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: [
                    'rgba(0, 212, 255, 0.8)',
                    'rgba(0, 255, 136, 0.8)',
                    'rgba(255, 204, 0, 0.8)',
                    'rgba(255, 68, 68, 0.8)',
                    'rgba(153, 102, 255, 0.8)',
                    'rgba(255, 159, 64, 0.8)'
                ],
                borderColor: [
                    'rgba(0, 212, 255, 1)',
                    'rgba(0, 255, 136, 1)',
                    'rgba(255, 204, 0, 1)',
                    'rgba(255, 68, 68, 1)',
                    'rgba(153, 102, 255, 1)',
                    'rgba(255, 159, 64, 1)'
                ],
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#ffffff',
                        font: {
                            family: 'Rajdhani'
                        }
                    }
                }
            }
        }
    });
}
