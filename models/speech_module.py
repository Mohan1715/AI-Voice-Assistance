import speech_recognition as sr
import pyttsx3
import threading
import queue
import time
from typing import Optional, Callable
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SpeechRecognitionModule:
    """Module for speech recognition using multiple engines"""
    
    def __init__(self, engine='google', language='en-US', timeout=5):
        """
        Initialize speech recognition module
        
        Args:
            engine: Recognition engine (google, whisper, sphinx)
            language: Language code (e.g., 'en-US', 'hi-IN')
            timeout: Timeout in seconds for listening
        """
        self.engine = engine
        self.language = language
        self.timeout = timeout
        self.recognizer = sr.Recognizer()
        self.is_listening = False
        self.audio_queue = queue.Queue()
        self.result_queue = queue.Queue()
        self.callback = None
        
        # Configure recognizer
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8
        self.recognizer.phrase_threshold = 0.3
        self.recognizer.non_speaking_duration = 0.5
        
        logger.info(f"Speech Recognition Module initialized with {engine} engine")
    
    def listen_once(self, timeout: Optional[int] = None) -> str:
        """
        Listen for a single voice command
        
        Args:
            timeout: Override default timeout
            
        Returns:
            Recognized text string
        """
        timeout = timeout or self.timeout
        
        try:
            with sr.Microphone() as source:
                logger.info("Adjusting for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                logger.info("Listening...")
                
                audio = self.recognizer.listen(source, timeout=timeout)
                logger.info("Processing audio...")
                
                text = self._recognize_audio(audio)
                logger.info(f"Recognized: {text}")
                return text
                
        except sr.WaitTimeoutError:
            logger.warning("Listening timeout - no speech detected")
            return ""
        except sr.UnknownValueError:
            logger.warning("Could not understand audio")
            return ""
        except sr.RequestError as e:
            logger.error(f"Speech recognition service error: {e}")
            return ""
        except Exception as e:
            logger.error(f"Error in speech recognition: {e}")
            return ""
    
    def _recognize_audio(self, audio) -> str:
        """Recognize audio using configured engine"""
        try:
            if self.engine == 'google':
                return self.recognizer.recognize_google(audio, language=self.language)
            elif self.engine == 'whisper':
                return self.recognizer.recognize_whisper(audio, language=self.language[:2])
            elif self.engine == 'sphinx':
                return self.recognizer.recognize_sphinx(audio, language=self.language)
            else:
                return self.recognizer.recognize_google(audio, language=self.language)
        except Exception as e:
            logger.error(f"Recognition error with {self.engine}: {e}")
            # Fallback to Google
            try:
                return self.recognizer.recognize_google(audio, language=self.language)
            except:
                return ""
    
    def start_continuous_listening(self, callback: Callable[[str], None]):
        """
        Start continuous listening in background thread
        
        Args:
            callback: Function to call with recognized text
        """
        self.callback = callback
        self.is_listening = True
        
        def listen_loop():
            while self.is_listening:
                try:
                    text = self.listen_once(timeout=2)
                    if text and self.callback:
                        self.callback(text)
                except Exception as e:
                    logger.error(f"Error in continuous listening: {e}")
                    time.sleep(0.5)
        
        self.listen_thread = threading.Thread(target=listen_loop, daemon=True)
        self.listen_thread.start()
        logger.info("Continuous listening started")
    
    def stop_continuous_listening(self):
        """Stop continuous listening"""
        self.is_listening = False
        if hasattr(self, 'listen_thread'):
            self.listen_thread.join(timeout=2)
        logger.info("Continuous listening stopped")
    
    def detect_wake_word(self, wake_word: str = "jarvis") -> bool:
        """
        Listen for wake word detection
        
        Args:
            wake_word: Word to detect
            
        Returns:
            True if wake word detected
        """
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=3)
                
                text = self._recognize_audio(audio).lower()
                logger.info(f"Wake word detection heard: {text}")
                
                return wake_word.lower() in text
                
        except Exception as e:
            logger.error(f"Wake word detection error: {e}")
            return False
    
    def set_language(self, language: str):
        """Change recognition language"""
        self.language = language
        logger.info(f"Language changed to {language}")
    
    def set_engine(self, engine: str):
        """Change recognition engine"""
        self.engine = engine
        logger.info(f"Engine changed to {engine}")


class TextToSpeechModule:
    """Module for text-to-speech conversion"""
    
    def __init__(self, engine='pyttsx3', voice_gender='male', rate=150, volume=0.9):
        """
        Initialize TTS module
        
        Args:
            engine: TTS engine (pyttsx3, gtts, edge)
            voice_gender: Voice gender (male, female)
            rate: Speech rate (words per minute)
            volume: Volume level (0.0 to 1.0)
        """
        self.engine = engine
        self.voice_gender = voice_gender
        self.rate = rate
        self.volume = volume
        self.tts_engine = None
        self.voices = []
        
        if engine == 'pyttsx3':
            self._init_pyttsx3()
        
        logger.info(f"TTS Module initialized with {engine} engine")
    
    def _init_pyttsx3(self):
        """Initialize pyttsx3 engine"""
        try:
            self.tts_engine = pyttsx3.init()
            self.voices = self.tts_engine.getProperty('voices')
            self._configure_voice()
        except Exception as e:
            logger.error(f"Error initializing pyttsx3: {e}")
    
    def _configure_voice(self):
        """Configure voice properties"""
        if not self.tts_engine:
            return
        
        # Set rate
        self.tts_engine.setProperty('rate', self.rate)
        
        # Set volume
        self.tts_engine.setProperty('volume', self.volume)
        
        # Set voice based on gender
        if self.voices:
            for voice in self.voices:
                if self.voice_gender == 'female' and 'female' in voice.name.lower():
                    self.tts_engine.setProperty('voice', voice.id)
                    break
                elif self.voice_gender == 'male' and 'male' in voice.name.lower():
                    self.tts_engine.setProperty('voice', voice.id)
                    break
            else:
                # Use first available voice if gender-specific not found
                self.tts_engine.setProperty('voice', self.voices[0].id)
    
    def speak(self, text: str, async_mode: bool = False):
        """
        Convert text to speech
        
        Args:
            text: Text to speak
            async_mode: If True, speak in background thread
        """
        if not text:
            logger.warning("Empty text provided to speak")
            return
        
        if self.engine == 'pyttsx3':
            self._speak_pyttsx3(text, async_mode)
        elif self.engine == 'gtts':
            self._speak_gtts(text)
        elif self.engine == 'edge':
            self._speak_edge(text)
        else:
            self._speak_pyttsx3(text, async_mode)
    
    def _speak_pyttsx3(self, text: str, async_mode: bool = False):
        """Speak using pyttsx3"""
        try:
            if async_mode:
                def speak_thread():
                    self.tts_engine.say(text)
                    self.tts_engine.runAndWait()
                
                thread = threading.Thread(target=speak_thread, daemon=True)
                thread.start()
            else:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
                
        except Exception as e:
            logger.error(f"Error speaking with pyttsx3: {e}")
    
    def _speak_gtts(self, text: str, language: str = 'en'):
        """Speak using gTTS (saves to file)"""
        try:
            from gtts import gTTS
            import os
            
            tts = gTTS(text=text, lang=language, slow=False)
            output_file = "static/audio/temp_speech.mp3"
            tts.save(output_file)
            
            # Play the audio file
            os.system(f"start {output_file}")
            
        except Exception as e:
            logger.error(f"Error speaking with gTTS: {e}")
    
    def _speak_edge(self, text: str):
        """Speak using Edge TTS"""
        try:
            import edge_tts
            import asyncio
            
            async def _speak():
                communicate = edge_tts.Communicate(text, voice="en-US-GuyNeural")
                await communicate.save("static/audio/temp_speech.mp3")
                import os
                os.system("start static/audio/temp_speech.mp3")
            
            asyncio.run(_speak())
            
        except Exception as e:
            logger.error(f"Error speaking with Edge TTS: {e}")
    
    def set_voice_gender(self, gender: str):
        """Change voice gender"""
        self.voice_gender = gender
        if self.engine == 'pyttsx3':
            self._configure_voice()
        logger.info(f"Voice gender changed to {gender}")
    
    def set_rate(self, rate: int):
        """Change speech rate"""
        self.rate = rate
        if self.tts_engine:
            self.tts_engine.setProperty('rate', rate)
        logger.info(f"Speech rate changed to {rate}")
    
    def set_volume(self, volume: float):
        """Change volume"""
        self.volume = max(0.0, min(1.0, volume))
        if self.tts_engine:
            self.tts_engine.setProperty('volume', self.volume)
        logger.info(f"Volume changed to {self.volume}")
    
    def get_available_voices(self) -> list:
        """Get list of available voices"""
        if self.engine == 'pyttsx3' and self.voices:
            return [voice.name for voice in self.voices]
        return []
    
    def stop(self):
        """Stop current speech"""
        if self.tts_engine:
            self.tts_engine.stop()
