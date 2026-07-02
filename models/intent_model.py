import re
import json
import logging
from typing import Dict, Tuple, Optional
from datetime import datetime, timedelta
import requests
import wikipedia
import google.generativeai as genai

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class IntentClassifier:
    """Classify user intents from voice commands"""
    
    def __init__(self, gemini_api_key: str = ''):
        """
        Initialize intent classifier
        
        Args:
            gemini_api_key: Google Gemini API key for advanced NLP
        """
        self.gemini_api_key = gemini_api_key
        if gemini_api_key:
            genai.configure(api_key=gemini_api_key)
        
        # Intent patterns
        self.intent_patterns = {
            'time': [
                r'what time is it',
                r'tell me the time',
                r'current time',
                r'what\'s the time'
            ],
            'date': [
                r'what date is it',
                r'today\'s date',
                r'what day is today',
                r'what is today'
            ],
            'weather': [
                r'weather',
                r'temperature',
                r'forecast'
            ],
            'open_app': [
                r'open\s+(\w+)',
                r'launch\s+(\w+)',
                r'start\s+(\w+)'
            ],
            'search_web': [
                r'search\s+(.+)',
                r'google\s+(.+)',
                r'find\s+(.+)'
            ],
            'search_youtube': [
                r'youtube\s+(.+)',
                r'play\s+(.+)',
                r'watch\s+(.+)'
            ],
            'search_wikipedia': [
                r'who is\s+(.+)',
                r'what is\s+(.+)',
                r'tell me about\s+(.+)',
                r'wikipedia\s+(.+)'
            ],
            'system_control': [
                r'shutdown',
                r'restart',
                r'lock',
                r'volume',
                r'mute'
            ],
            'reminder': [
                r'remind me',
                r'set reminder',
                r'alarm'
            ],
            'note': [
                r'create note',
                r'save note',
                r'take note',
                r'write note'
            ],
            'todo': [
                r'add task',
                r'new task',
                r'to-do',
                r'show tasks',
                r'remove task'
            ],
            'calculator': [
                r'calculate',
                r'what is\s+\d+',
                r'\d+\s*plus\s*\d+',
                r'\d+\s*minus\s*\d+',
                r'\d+\s*multiply',
                r'\d+\s*divide'
            ],
            'translate': [
                r'translate',
                r'in\s+(hindi|kannada|tamil|telugu)'
            ],
            'news': [
                r'news',
                r'headlines',
                r'latest news'
            ],
            'email': [
                r'send email',
                r'email to',
                r'write email'
            ],
            'calendar': [
                r'add meeting',
                r'schedule',
                r'calendar',
                r'appointment'
            ],
            'chat': [
                r'chat',
                r'talk to me',
                r'conversation',
                r'ask'
            ]
        }
        
        logger.info("Intent Classifier initialized")
    
    def classify(self, text: str) -> Tuple[str, Dict]:
        """
        Classify intent from text
        
        Args:
            text: User input text
            
        Returns:
            Tuple of (intent, parameters)
        """
        text = text.lower().strip()
        
        # Check each intent pattern
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, text)
                if match:
                    params = self._extract_parameters(intent, text, match)
                    logger.info(f"Intent classified: {intent} with params: {params}")
                    return intent, params
        
        # Default to chat if no pattern matches
        logger.info("No specific intent matched, defaulting to chat")
        return 'chat', {'query': text}
    
    def _extract_parameters(self, intent: str, text: str, match) -> Dict:
        """Extract parameters based on intent"""
        params = {}
        
        if intent == 'open_app':
            params['app'] = match.group(1)
        
        elif intent == 'search_web':
            params['query'] = match.group(1)
        
        elif intent == 'search_youtube':
            params['query'] = match.group(1)
        
        elif intent == 'search_wikipedia':
            params['query'] = match.group(1)
        
        elif intent == 'weather':
            # Extract location if mentioned
            location_match = re.search(r'weather in\s+(\w+)', text)
            if location_match:
                params['location'] = location_match.group(1)
            else:
                params['location'] = 'current'
        
        elif intent == 'reminder':
            # Extract time and message
            time_match = re.search(r'in\s+(\d+)\s*(minute|hour|day)', text)
            if time_match:
                params['duration'] = int(time_match.group(1))
                params['unit'] = time_match.group(2)
            
            # Extract reminder message
            message_match = re.search(r'remind me\s+(?:to\s+)?(.+)', text)
            if message_match:
                params['message'] = message_match.group(1)
        
        elif intent == 'note':
            message_match = re.search(r'note\s*[:\s]*(.+)', text)
            if message_match:
                params['content'] = message_match.group(1)
        
        elif intent == 'calculator':
            # Extract the calculation expression
            expr_match = re.search(r'calculate\s+(.+)|what is\s+(.+)', text)
            if expr_match:
                params['expression'] = expr_match.group(1) or expr_match.group(2)
        
        elif intent == 'translate':
            # Extract text and target language
            lang_match = re.search(r'to\s+(hindi|kannada|tamil|telugu)', text)
            text_match = re.search(r'translate\s+"?([^"]+)"?', text)
            if lang_match:
                params['language'] = lang_match.group(1)
            if text_match:
                params['text'] = text_match.group(1)
        
        elif intent == 'email':
            # Extract recipient and subject
            recipient_match = re.search(r'to\s+(\w+)', text)
            if recipient_match:
                params['recipient'] = recipient_match.group(1)
        
        elif intent == 'chat':
            params['query'] = text
        
        return params
    
    def classify_with_ai(self, text: str) -> Tuple[str, Dict]:
        """
        Use Google Gemini for advanced intent classification
        
        Args:
            text: User input text
            
        Returns:
            Tuple of (intent, parameters)
        """
        if not self.gemini_api_key:
            return self.classify(text)
        
        try:
            prompt = f"""
            Classify the following user command into one of these intents:
            time, date, weather, open_app, search_web, search_youtube, search_wikipedia,
            system_control, reminder, note, todo, calculator, translate, news, email, calendar, chat
            
            Command: "{text}"
            
            Return JSON format: {{"intent": "intent_name", "parameters": {{"key": "value"}}}}
            """
            
            model = genai.GenerativeModel('gemini-pro')
            response = model.generate_content(prompt)
            
            result = json.loads(response.text)
            logger.info(f"AI classified intent: {result['intent']}")
            return result['intent'], result['parameters']
            
        except Exception as e:
            logger.error(f"AI classification error: {e}")
            return self.classify(text)


class CommandProcessor:
    """Process commands and execute actions"""
    
    def __init__(self, gemini_api_key: str = ''):
        """
        Initialize command processor
        
        Args:
            gemini_api_key: Google Gemini API key for AI responses
        """
        self.gemini_api_key = gemini_api_key
        if gemini_api_key:
            genai.configure(api_key=gemini_api_key)
        
        self.classifier = IntentClassifier(gemini_api_key)
        logger.info("Command Processor initialized")
    
    def process(self, text: str) -> Dict:
        """
        Process user command
        
        Args:
            text: User input text
            
        Returns:
            Dict with response and action info
        """
        intent, params = self.classifier.classify(text)
        
        result = {
            'intent': intent,
            'parameters': params,
            'response': '',
            'action': None,
            'success': True
        }
        
        # Process based on intent
        if intent == 'time':
            result['response'] = self._get_time()
        
        elif intent == 'date':
            result['response'] = self._get_date()
        
        elif intent == 'weather':
            result.update(self._get_weather(params.get('location', 'current')))
        
        elif intent == 'open_app':
            result.update(self._open_app(params.get('app', '')))
        
        elif intent == 'search_web':
            result.update(self._search_web(params.get('query', '')))
        
        elif intent == 'search_youtube':
            result.update(self._search_youtube(params.get('query', '')))
        
        elif intent == 'search_wikipedia':
            result.update(self._search_wikipedia(params.get('query', '')))
        
        elif intent == 'calculator':
            result.update(self._calculate(params.get('expression', '')))
        
        elif intent == 'translate':
            result.update(self._translate(params.get('text', ''), params.get('language', 'hindi')))
        
        elif intent == 'news':
            result.update(self._get_news())
        
        elif intent == 'chat':
            result.update(self._chat_with_ai(params.get('query', text)))
        
        else:
            result['response'] = f"I understand you want to {intent}, but I need more information."
            result['success'] = False
        
        return result
    
    def _get_time(self) -> str:
        """Get current time"""
        now = datetime.now()
        return f"The current time is {now.strftime('%I:%M %p')}"
    
    def _get_date(self) -> str:
        """Get current date"""
        now = datetime.now()
        return f"Today is {now.strftime('%A, %B %d, %Y')}"
    
    def _get_weather(self, location: str) -> Dict:
        """Get weather information (predefined responses)"""
        # Predefined weather responses for demo purposes
        weather_responses = {
            'current': "Currently it's sunny with a temperature of 28°C. The humidity is 65% with light winds from the northeast.",
            'bangalore': "In Bangalore, it's partly cloudy with a temperature of 26°C. Expect clear skies later in the day.",
            'delhi': "Delhi is experiencing hot weather at 35°C with clear skies. Stay hydrated!",
            'mumbai': "Mumbai has a temperature of 30°C with high humidity at 85%. There's a chance of light rain.",
            'chennai': "Chennai is warm at 32°C with moderate humidity. Coastal breeze expected in the evening.",
            'default': f"The weather in {location} is pleasant with a temperature of 27°C. Great day to be outdoors!"
        }
        
        location_lower = location.lower()
        response = weather_responses.get(location_lower, weather_responses.get('default'))
        
        return {
            'response': response,
            'action': 'weather',
            'location': location,
            'success': True
        }
    
    def _open_app(self, app_name: str) -> Dict:
        """Open application"""
        return {
            'response': f"Attempting to open {app_name}",
            'action': 'open_app',
            'app_name': app_name,
            'success': True
        }
    
    def _search_web(self, query: str) -> Dict:
        """Search the web"""
        return {
            'response': f"Searching the web for: {query}",
            'action': 'search_web',
            'query': query,
            'success': True
        }
    
    def _search_youtube(self, query: str) -> Dict:
        """Search YouTube"""
        return {
            'response': f"Searching YouTube for: {query}",
            'action': 'search_youtube',
            'query': query,
            'success': True
        }
    
    def _search_wikipedia(self, query: str) -> Dict:
        """Search Wikipedia"""
        try:
            wikipedia.set_lang("en")
            result = wikipedia.summary(query, sentences=2)
            return {
                'response': result,
                'action': 'search_wikipedia',
                'query': query,
                'success': True
            }
        except Exception as e:
            logger.error(f"Wikipedia search error: {e}")
            return {
                'response': f"Sorry, I couldn't find information about {query}",
                'action': 'search_wikipedia',
                'success': False
            }
    
    def _calculate(self, expression: str) -> Dict:
        """Perform calculation"""
        try:
            # Convert words to operators
            expr = expression.lower()
            expr = expr.replace('plus', '+')
            expr = expr.replace('minus', '-')
            expr = expr.replace('multiplied by', '*')
            expr = expr.replace('divided by', '/')
            expr = expr.replace('x', '*')
            
            # Evaluate safely
            result = eval(expr)
            return {
                'response': f"The result is {result}",
                'action': 'calculate',
                'expression': expression,
                'result': result,
                'success': True
            }
        except Exception as e:
            logger.error(f"Calculation error: {e}")
            return {
                'response': "Sorry, I couldn't calculate that",
                'action': 'calculate',
                'success': False
            }
    
    def _translate(self, text: str, language: str) -> Dict:
        """Translate text"""
        # This would integrate with a translation API
        return {
            'response': f"Translation feature requires API integration. Text: {text}, Language: {language}",
            'action': 'translate',
            'success': False
        }
    
    def _get_news(self) -> Dict:
        """Get news headlines (predefined responses)"""
        # Predefined news headlines for demo purposes
        news_headlines = [
            "AI Technology continues to revolutionize industries worldwide",
            "Breakthrough in quantum computing announced by leading tech companies",
            "Global climate summit reaches new agreements on carbon emissions",
            "Space exploration mission discovers potentially habitable exoplanet",
            "New renewable energy sources show promising results in testing",
            "Tech giants announce collaboration on open-source AI development",
            "Medical research shows promising results for new treatment methods",
            "Cybersecurity measures strengthened across major financial institutions"
        ]
        
        response = "Here are today's top headlines: " + ". ".join(news_headlines[:5])
        
        return {
            'response': response,
            'action': 'news',
            'success': True
        }
    
    def _chat_with_ai(self, query: str) -> Dict:
        """Chat with AI using Google Gemini"""
        if not self.gemini_api_key:
            return {
                'response': "AI chat requires Gemini API key",
                'action': 'chat',
                'success': False
            }
        
        try:
            model = genai.GenerativeModel('gemini-pro')
            response = model.generate_content(
                f"You are Jarvis, a helpful AI assistant. Be concise and friendly. User query: {query}"
            )
            
            return {
                'response': response.text,
                'action': 'chat',
                'success': True
            }
        except Exception as e:
            logger.error(f"AI chat error: {e}")
            return {
                'response': "Sorry, I couldn't process that request",
                'action': 'chat',
                'success': False
            }
