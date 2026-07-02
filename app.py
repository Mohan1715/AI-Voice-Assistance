from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import logging
import os

from config import Config
from models.database import db, User, Note, Reminder, Task, CommandHistory, UserSettings, CalendarEvent, init_database
from models.speech_module import SpeechRecognitionModule, TextToSpeechModule
from models.intent_model import IntentClassifier, CommandProcessor
from models.automation_module import AutomationModule

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config.from_object(Config)

# Initialize database
db.init_app(app)
init_database(app)

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Initialize modules
speech_module = None
tts_module = None
command_processor = None
automation_module = None

def initialize_modules():
    """Initialize AI modules"""
    global speech_module, tts_module, command_processor, automation_module
    
    try:
        speech_module = SpeechRecognitionModule(
            engine=Config.SPEECH_RECOGNITION_ENGINE,
            language=Config.SPEECH_LANGUAGE,
            timeout=Config.SPEECH_TIMEOUT
        )
        
        tts_module = TextToSpeechModule(
            engine=Config.TTS_ENGINE,
            voice_gender=Config.TTS_VOICE_GENDER,
            rate=Config.TTS_VOICE_RATE,
            volume=Config.TTS_VOICE_VOLUME
        )
        
        command_processor = CommandProcessor(gemini_api_key=Config.GEMINI_API_KEY)
        
        automation_module = AutomationModule(app_paths=Config.APPLICATIONS)
        
        logger.info("All modules initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing modules: {e}")

# Routes
@app.route('/')
def index():
    """Landing page"""
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            user.last_login = datetime.utcnow()
            db.session.commit()
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        full_name = request.form.get('full_name')
        
        # Check if user already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('register'))
        
        # Create new user
        user = User(
            username=username,
            email=email,
            full_name=full_name
        )
        user.set_password(password)
        
        # Create default settings
        settings = UserSettings(
            user=user,
            tts_voice_gender=Config.TTS_VOICE_GENDER,
            tts_voice_rate=Config.TTS_VOICE_RATE,
            tts_voice_volume=Config.TTS_VOICE_VOLUME,
            speech_language=Config.SPEECH_LANGUAGE,
            wake_word=Config.WAKE_WORD
        )
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard"""
    # Get user's recent activity
    recent_commands = CommandHistory.query.filter_by(user_id=current_user.id)\
        .order_by(CommandHistory.created_at.desc()).limit(10).all()
    
    # Get user's notes
    notes = Note.query.filter_by(user_id=current_user.id)\
        .order_by(Note.created_at.desc()).limit(5).all()
    
    # Get user's tasks
    tasks = Task.query.filter_by(user_id=current_user.id, is_completed=False)\
        .order_by(Task.created_at.desc()).limit(5).all()
    
    # Get user's reminders
    reminders = Reminder.query.filter_by(user_id=current_user.id, is_completed=False)\
        .order_by(Reminder.reminder_time).limit(5).all()
    
    return render_template('dashboard.html',
                         recent_commands=recent_commands,
                         notes=notes,
                         tasks=tasks,
                         reminders=reminders)

@app.route('/settings')
@login_required
def settings():
    """User settings page"""
    user_settings = current_user.settings
    return render_template('settings.html', settings=user_settings)

@app.route('/api/voice/command', methods=['POST'])
@login_required
def voice_command():
    """Process voice command"""
    try:
        data = request.get_json()
        command = data.get('command', '')
        
        if not command:
            return jsonify({'success': False, 'message': 'No command provided'}), 400
        
        # Process command
        result = command_processor.process(command)
        
        # Log command to history
        history = CommandHistory(
            user_id=current_user.id,
            command=command,
            intent=result['intent'],
            response=result['response'],
            status='success' if result['success'] else 'error'
        )
        db.session.add(history)
        db.session.commit()
        
        # Execute automation if needed
        if result.get('action') and automation_module:
            if result['action'] == 'open_app':
                app_name = result.get('parameters', {}).get('app_name', '')
                automation_result = automation_module.open_application(app_name)
                result['automation_result'] = automation_result
            elif result['action'] == 'search_web':
                query = result.get('parameters', {}).get('query', '')
                automation_result = automation_module.search_web(query)
                result['automation_result'] = automation_result
            elif result['action'] == 'search_youtube':
                query = result.get('parameters', {}).get('query', '')
                automation_result = automation_module.search_youtube(query)
                result['automation_result'] = automation_result
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Error processing voice command: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/voice/listen', methods=['POST'])
@login_required
def voice_listen():
    """Listen to voice input"""
    try:
        if not speech_module:
            return jsonify({'success': False, 'message': 'Speech module not initialized'}), 500
        
        # Listen for voice input
        text = speech_module.listen_once()
        
        if text:
            return jsonify({'success': True, 'text': text})
        else:
            return jsonify({'success': False, 'message': 'No speech detected'}), 400
    
    except Exception as e:
        logger.error(f"Error listening to voice: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/tts/speak', methods=['POST'])
@login_required
def tts_speak():
    """Text-to-speech"""
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({'success': False, 'message': 'No text provided'}), 400
        
        if not tts_module:
            return jsonify({'success': False, 'message': 'TTS module not initialized'}), 500
        
        # Speak the text
        tts_module.speak(text, async_mode=True)
        
        return jsonify({'success': True, 'message': 'Speaking...'})
    
    except Exception as e:
        logger.error(f"Error in TTS: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/notes', methods=['GET', 'POST'])
@login_required
def notes():
    """Manage notes"""
    if request.method == 'POST':
        data = request.get_json()
        title = data.get('title', '')
        content = data.get('content', '')
        
        if not title or not content:
            return jsonify({'success': False, 'message': 'Title and content required'}), 400
        
        note = Note(
            user_id=current_user.id,
            title=title,
            content=content
        )
        db.session.add(note)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Note created', 'note_id': note.id})
    
    else:
        notes = Note.query.filter_by(user_id=current_user.id)\
            .order_by(Note.created_at.desc()).all()
        
        notes_list = [{
            'id': note.id,
            'title': note.title,
            'content': note.content,
            'created_at': note.created_at.isoformat()
        } for note in notes]
        
        return jsonify({'success': True, 'notes': notes_list})

@app.route('/api/notes/<int:note_id>', methods=['DELETE'])
@login_required
def delete_note(note_id):
    """Delete a note"""
    note = Note.query.filter_by(id=note_id, user_id=current_user.id).first()
    
    if not note:
        return jsonify({'success': False, 'message': 'Note not found'}), 404
    
    db.session.delete(note)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Note deleted'})

@app.route('/api/tasks', methods=['GET', 'POST'])
@login_required
def tasks():
    """Manage tasks"""
    if request.method == 'POST':
        data = request.get_json()
        title = data.get('title', '')
        description = data.get('description', '')
        priority = data.get('priority', 'medium')
        
        if not title:
            return jsonify({'success': False, 'message': 'Title required'}), 400
        
        task = Task(
            user_id=current_user.id,
            title=title,
            description=description,
            priority=priority
        )
        db.session.add(task)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Task created', 'task_id': task.id})
    
    else:
        tasks = Task.query.filter_by(user_id=current_user.id)\
            .order_by(Task.created_at.desc()).all()
        
        tasks_list = [{
            'id': task.id,
            'title': task.title,
            'description': task.description,
            'priority': task.priority,
            'is_completed': task.is_completed,
            'created_at': task.created_at.isoformat()
        } for task in tasks]
        
        return jsonify({'success': True, 'tasks': tasks_list})

@app.route('/api/tasks/<int:task_id>', methods=['PUT', 'DELETE'])
@login_required
def manage_task(task_id):
    """Update or delete a task"""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
    
    if not task:
        return jsonify({'success': False, 'message': 'Task not found'}), 404
    
    if request.method == 'PUT':
        data = request.get_json()
        
        if 'is_completed' in data:
            task.is_completed = data['is_completed']
            if task.is_completed:
                task.completed_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Task updated'})
    
    else:
        db.session.delete(task)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Task deleted'})

@app.route('/api/reminders', methods=['GET', 'POST'])
@login_required
def reminders():
    """Manage reminders"""
    if request.method == 'POST':
        data = request.get_json()
        title = data.get('title', '')
        description = data.get('description', '')
        reminder_time = data.get('reminder_time')
        
        if not title or not reminder_time:
            return jsonify({'success': False, 'message': 'Title and reminder time required'}), 400
        
        reminder = Reminder(
            user_id=current_user.id,
            title=title,
            description=description,
            reminder_time=datetime.fromisoformat(reminder_time)
        )
        db.session.add(reminder)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Reminder created', 'reminder_id': reminder.id})
    
    else:
        reminders = Reminder.query.filter_by(user_id=current_user.id)\
            .order_by(Reminder.reminder_time).all()
        
        reminders_list = [{
            'id': reminder.id,
            'title': reminder.title,
            'description': reminder.description,
            'reminder_time': reminder.reminder_time.isoformat(),
            'is_completed': reminder.is_completed
        } for reminder in reminders]
        
        return jsonify({'success': True, 'reminders': reminders_list})

@app.route('/api/reminders/<int:reminder_id>', methods=['PUT', 'DELETE'])
@login_required
def manage_reminder(reminder_id):
    """Update or delete a reminder"""
    reminder = Reminder.query.filter_by(id=reminder_id, user_id=current_user.id).first()
    
    if not reminder:
        return jsonify({'success': False, 'message': 'Reminder not found'}), 404
    
    if request.method == 'PUT':
        data = request.get_json()
        
        if 'is_completed' in data:
            reminder.is_completed = data['is_completed']
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Reminder updated'})
    
    else:
        db.session.delete(reminder)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Reminder deleted'})

@app.route('/api/settings', methods=['POST'])
@login_required
def update_settings():
    """Update user settings"""
    data = request.get_json()
    
    settings = current_user.settings
    if not settings:
        settings = UserSettings(user=current_user)
        db.session.add(settings)
    
    if 'tts_voice_gender' in data:
        settings.tts_voice_gender = data['tts_voice_gender']
        if tts_module:
            tts_module.set_voice_gender(data['tts_voice_gender'])
    
    if 'tts_voice_rate' in data:
        settings.tts_voice_rate = data['tts_voice_rate']
        if tts_module:
            tts_module.set_rate(data['tts_voice_rate'])
    
    if 'tts_voice_volume' in data:
        settings.tts_voice_volume = data['tts_voice_volume']
        if tts_module:
            tts_module.set_volume(data['tts_voice_volume'])
    
    if 'speech_language' in data:
        settings.speech_language = data['speech_language']
        if speech_module:
            speech_module.set_language(data['speech_language'])
    
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Settings updated'})

@app.route('/api/history')
@login_required
def command_history():
    """Get command history"""
    history = CommandHistory.query.filter_by(user_id=current_user.id)\
        .order_by(CommandHistory.created_at.desc()).limit(50).all()
    
    history_list = [{
        'id': h.id,
        'command': h.command,
        'intent': h.intent,
        'response': h.response,
        'status': h.status,
        'created_at': h.created_at.isoformat()
    } for h in history]
    
    return jsonify({'success': True, 'history': history_list})

@app.route('/api/analytics')
@login_required
def analytics():
    """Get user analytics"""
    total_commands = CommandHistory.query.filter_by(user_id=current_user.id).count()
    successful_commands = CommandHistory.query.filter_by(user_id=current_user.id, status='success').count()
    total_notes = Note.query.filter_by(user_id=current_user.id).count()
    total_tasks = Task.query.filter_by(user_id=current_user.id).count()
    completed_tasks = Task.query.filter_by(user_id=current_user.id, is_completed=True).count()
    
    # Get command distribution by intent
    intents = db.session.query(
        CommandHistory.intent,
        db.func.count(CommandHistory.id)
    ).filter_by(user_id=current_user.id).group_by(CommandHistory.intent).all()
    
    intent_distribution = {intent: count for intent, count in intents}
    
    return jsonify({
        'success': True,
        'analytics': {
            'total_commands': total_commands,
            'successful_commands': successful_commands,
            'success_rate': (successful_commands / total_commands * 100) if total_commands > 0 else 0,
            'total_notes': total_notes,
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'task_completion_rate': (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0,
            'intent_distribution': intent_distribution
        }
    })

if __name__ == '__main__':
    initialize_modules()
    app.run(debug=True, host='0.0.0.0', port=5000)
