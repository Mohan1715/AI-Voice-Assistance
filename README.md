<<<<<<< HEAD
# JARVIS AI - Voice Assistant

A complete AI-powered voice assistant inspired by Jarvis from Iron Man, built with Python, Flask, and modern web technologies. Features voice recognition, natural language processing, system automation, and a futuristic UI.

## Features

### Core Capabilities
- **Voice Recognition**: Real-time speech recognition using Google Speech API, Whisper, or Sphinx
- **Text-to-Speech**: Natural voice responses with customizable voice settings
- **Natural Language Understanding**: Intent classification and command processing
- **System Automation**: Open applications, control system settings, automate tasks
- **Web Search**: Search Google, YouTube, and Wikipedia instantly
- **Productivity Tools**: Notes, reminders, tasks, and calendar management
- **AI Chat Mode**: Powered by OpenAI GPT for intelligent conversations

### Voice Commands
- **Time & Date**: "What time is it?", "Tell me today's date"
- **Weather**: "What's the weather?", "Weather in Bangalore"
- **Applications**: "Open Chrome", "Launch VS Code", "Start Calculator"
- **Web Search**: "Search Python tutorials", "Find AI news"
- **YouTube**: "Play music videos", "Search Python tutorials"
- **Wikipedia**: "Who is Elon Musk?", "Tell me about Machine Learning"
- **Calculator**: "What is 25 plus 37?", "Calculate 12 multiplied by 9"
- **System Control**: "Increase volume", "Shutdown computer", "Lock system"
- **Productivity**: "Create note", "Add task", "Remind me in 30 minutes"

### Multi-Language Support
- English, Hindi, Kannada, Tamil, Telugu
- Both voice input and output supported

### User Interface
- Futuristic Jarvis-inspired design
- Glassmorphism effects with neon blue glow
- Animated particle background
- Responsive design for all devices
- Dark cyberpunk theme

## Project Structure

```
AI_VOICE_ASSISTANT/
│
├── app.py                      # Main Flask application
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
│
├── models/
│   ├── database.py            # Database models and initialization
│   ├── speech_module.py       # Speech recognition and TTS
│   ├── intent_model.py        # NLP and command processing
│   └── automation_module.py   # System automation
│
├── templates/
│   ├── index.html             # Landing page
│   ├── login.html             # User login
│   ├── register.html          # User registration
│   ├── dashboard.html         # Main dashboard
│   └── settings.html          # User settings
│
├── static/
│   ├── css/
│   │   └── style.css          # Main stylesheet
│   ├── js/
│   │   ├── particles.js       # Particle animation
│   │   ├── main.js            # Landing page scripts
│   │   ├── dashboard.js       # Dashboard functionality
│   │   └── settings.js        # Settings page scripts
│   ├── audio/                 # Audio files
│   └── images/                # Image assets
│
├── database/
│   └── assistant.db           # SQLite database
│
└── assets/                    # Additional assets
```

## Technology Stack

### Backend
- **Python 3.8+**
- **Flask** - Web framework
- **Flask-SQLAlchemy** - Database ORM
- **Flask-Login** - User authentication

### AI/NLP
- **Google Gemini API** - AI-powered conversations
- **SpeechRecognition** - Voice recognition
- **pyttsx3** - Text-to-speech
- **gTTS** - Google Text-to-Speech
- **wikipedia** - Wikipedia API
- **NLTK** - Natural Language Toolkit

### Automation
- **PyAutoGUI** - GUI automation
- **psutil** - System information
- **subprocess** - System commands

### Frontend
- **HTML5, CSS3, JavaScript**
- **Chart.js** - Analytics charts
- **Font Awesome** - Icons
- **Google Fonts** - Orbitron, Rajdhani

### Database
- **SQLite** - User data and history

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Setup Steps

1. **Clone or download the project**
   ```bash
   cd AI-voice-assitance
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   Create a `.env` file in the project root:
   ```env
   SECRET_KEY=your-secret-key-here
   GEMINI_API_KEY=your-gemini-api-key
   WEATHER_API_KEY=your-weather-api-key
   NEWS_API_KEY=your-news-api-key
   EMAIL_HOST=smtp.gmail.com
   EMAIL_PORT=587
   EMAIL_USER=your-email@gmail.com
   EMAIL_PASSWORD=your-app-password
   ```

5. **Initialize the database**
   ```bash
   python -c "from app import app, init_database; from models.database import db; init_database(app)"
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

7. **Access the application**
   Open your browser and navigate to: `http://localhost:5000`

## Usage

### Getting Started

1. **Register an account**
   - Click "Register" on the landing page
   - Fill in your details and create an account

2. **Login**
   - Use your credentials to login
   - You'll be redirected to the dashboard

3. **Voice Commands**
   - Click the microphone button on the dashboard
   - Speak your command
   - JARVIS will process and respond

### Dashboard Features

- **Voice Assistant**: Main interface for voice commands
- **Notes**: Create and manage notes
- **Tasks**: Track your to-do items with priorities
- **Reminders**: Set reminders for important events
- **History**: View your command history
- **Analytics**: Track your usage statistics

### Settings

Customize your experience:
- Voice gender (Male/Female)
- Speech rate
- Volume
- Language
- Wake word detection
- Theme preferences

## API Endpoints

### Authentication
- `POST /register` - User registration
- `POST /login` - User login
- `GET /logout` - User logout

### Voice Commands
- `POST /api/voice/command` - Process voice command
- `POST /api/voice/listen` - Listen to voice input
- `POST /api/tts/speak` - Text-to-speech

### Productivity
- `GET /api/notes` - Get all notes
- `POST /api/notes` - Create note
- `DELETE /api/notes/<id>` - Delete note
- `GET /api/tasks` - Get all tasks
- `POST /api/tasks` - Create task
- `PUT /api/tasks/<id>` - Update task
- `DELETE /api/tasks/<id>` - Delete task
- `GET /api/reminders` - Get all reminders
- `POST /api/reminders` - Create reminder
- `PUT /api/reminders/<id>` - Update reminder
- `DELETE /api/reminders/<id>` - Delete reminder

### Settings & Analytics
- `POST /api/settings` - Update user settings
- `GET /api/history` - Get command history
- `GET /api/analytics` - Get user analytics

## Configuration

Edit `config.py` to customize:

- Database settings
- API keys
- Speech recognition engine
- TTS engine and settings
- Application paths (for opening apps)
- Feature flags

## Troubleshooting

### Common Issues

**Speech recognition not working**
- Ensure microphone permissions are granted
- Check if PyAudio is installed correctly
- Try different speech recognition engines

**TTS not speaking**
- Check audio output settings
- Verify pyttsx3 installation
- Try alternative TTS engines (gTTS, Edge TTS)

**Applications not opening**
- Update application paths in `config.py`
- Ensure paths are correct for your OS
- Check application installation

**Database errors**
- Delete `database/assistant.db` and reinitialize
- Check database permissions
- Ensure SQLite is installed

## Advanced Features

### Wake Word Detection
Enable continuous listening with wake word "Hey Jarvis":
```python
# In config.py
ENABLE_WAKE_WORD = True
WAKE_WORD = 'jarvis'
```

### OpenAI Integration
For AI-powered conversations:
1. Get an API key from https://platform.openai.com/
2. Set `OPENAI_API_KEY` in config.py or environment variables
3. Use chat mode in the dashboard

### Custom Commands
Add custom commands in `models/intent_model.py`:
```python
self.intent_patterns['custom_command'] = [
    r'your pattern here'
]
```

## Security Notes

- Change the default `SECRET_KEY` in production
- Use environment variables for sensitive data
- Enable HTTPS in production
- Implement rate limiting for API endpoints
- Regularly update dependencies

## Contributing

Contributions are welcome! Areas for improvement:
- Additional voice commands
- More language support
- Enhanced UI animations
- Additional integrations (smart home, etc.)
- Performance optimizations

## License

This project is for educational purposes. Please ensure compliance with:
- OpenAI API terms of service
- Google Speech API terms
- Third-party library licenses

## Acknowledgments

- Inspired by Jarvis from Iron Man
- Built with Flask, OpenAI, and various Python libraries
- UI design inspired by futuristic interfaces

## Support

For issues or questions:
- Check the troubleshooting section
- Review API documentation
- Check logs for error messages

## Future Enhancements

- Face recognition login
- Emotion detection from voice
- Smart home integration
- AI meeting assistant
- PDF reading assistant
- Voice-controlled coding assistant
- Mobile app version

---

**Built with ❤️ using Python, Flask, and AI technologies**
=======
# AI-Voice-Assistance
>>>>>>> 445aa32f59aec927d1335d724705ca5aa104dcb5
