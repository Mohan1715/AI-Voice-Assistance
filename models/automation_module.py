import os
import subprocess
import platform
import webbrowser
import pyautogui
import time
import logging
from typing import Dict, Optional
import psutil

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AutomationModule:
    """Module for system automation and control"""
    
    def __init__(self, app_paths: Dict[str, str] = None):
        """
        Initialize automation module
        
        Args:
            app_paths: Dictionary mapping app names to their paths
        """
        self.system = platform.system()
        self.app_paths = app_paths or self._get_default_app_paths()
        logger.info(f"Automation Module initialized for {self.system}")
    
    def _get_default_app_paths(self) -> Dict[str, str]:
        """Get default application paths based on OS"""
        if self.system == 'Windows':
            return {
                'chrome': r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                'vscode': r'C:\Users\s1805\AppData\Local\Programs\Microsoft VS Code\Code.exe',
                'notepad': r'C:\Windows\System32\notepad.exe',
                'calculator': r'C:\Windows\System32\calc.exe',
                'spotify': r'C:\Users\s1805\AppData\Roaming\Spotify\Spotify.exe',
                'whatsapp': r'C:\Users\s1805\AppData\Local\WhatsApp\WhatsApp.exe',
                'cmd': r'C:\Windows\System32\cmd.exe',
                'explorer': r'C:\Windows\explorer.exe',
                'word': r'C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE',
                'excel': r'C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE',
                'powerpoint': r'C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE'
            }
        elif self.system == 'Darwin':  # macOS
            return {
                'chrome': '/Applications/Google Chrome.app',
                'vscode': '/Applications/Visual Studio Code.app',
                'notepad': '/Applications/TextEdit.app',
                'calculator': '/Applications/Calculator.app',
                'spotify': '/Applications/Spotify.app',
                'safari': '/Applications/Safari.app'
            }
        else:  # Linux
            return {
                'chrome': '/usr/bin/google-chrome',
                'firefox': '/usr/bin/firefox',
                'vscode': '/usr/bin/code',
                'calculator': '/usr/bin/gnome-calculator',
                'terminal': '/usr/bin/gnome-terminal'
            }
    
    def open_application(self, app_name: str) -> Dict:
        """
        Open an application
        
        Args:
            app_name: Name of the application to open
            
        Returns:
            Dict with success status and message
        """
        app_name = app_name.lower().strip()
        
        # Check if app is in known paths
        if app_name in self.app_paths:
            app_path = self.app_paths[app_name]
            if os.path.exists(app_path):
                try:
                    if self.system == 'Windows':
                        os.startfile(app_path)
                    elif self.system == 'Darwin':
                        subprocess.run(['open', app_path])
                    else:
                        subprocess.run([app_path])
                    
                    logger.info(f"Opened {app_name}")
                    return {
                        'success': True,
                        'message': f"Successfully opened {app_name}"
                    }
                except Exception as e:
                    logger.error(f"Error opening {app_name}: {e}")
                    return {
                        'success': False,
                        'message': f"Failed to open {app_name}: {str(e)}"
                    }
            else:
                return {
                    'success': False,
                    'message': f"Application path not found: {app_path}"
                }
        
        # Try to open using web browser for web apps
        web_apps = {
            'youtube': 'https://www.youtube.com',
            'gmail': 'https://mail.google.com',
            'google': 'https://www.google.com',
            'facebook': 'https://www.facebook.com',
            'twitter': 'https://www.twitter.com',
            'linkedin': 'https://www.linkedin.com',
            'github': 'https://www.github.com'
        }
        
        if app_name in web_apps:
            webbrowser.open(web_apps[app_name])
            return {
                'success': True,
                'message': f"Opened {app_name} in browser"
            }
        
        return {
            'success': False,
            'message': f"Unknown application: {app_name}"
        }
    
    def open_website(self, url: str) -> Dict:
        """
        Open a website in browser
        
        Args:
            url: URL to open
            
        Returns:
            Dict with success status
        """
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            webbrowser.open(url)
            logger.info(f"Opened website: {url}")
            return {
                'success': True,
                'message': f"Opened {url}"
            }
        except Exception as e:
            logger.error(f"Error opening website: {e}")
            return {
                'success': False,
                'message': f"Failed to open website: {str(e)}"
            }
    
    def search_web(self, query: str) -> Dict:
        """
        Search the web
        
        Args:
            query: Search query
            
        Returns:
            Dict with success status
        """
        try:
            search_url = f"https://www.google.com/search?q={query}"
            webbrowser.open(search_url)
            logger.info(f"Searched web for: {query}")
            return {
                'success': True,
                'message': f"Searching for: {query}"
            }
        except Exception as e:
            logger.error(f"Error searching web: {e}")
            return {
                'success': False,
                'message': f"Failed to search: {str(e)}"
            }
    
    def search_youtube(self, query: str) -> Dict:
        """
        Search YouTube
        
        Args:
            query: Search query
            
        Returns:
            Dict with success status
        """
        try:
            search_url = f"https://www.youtube.com/results?search_query={query}"
            webbrowser.open(search_url)
            logger.info(f"Searched YouTube for: {query}")
            return {
                'success': True,
                'message': f"Searching YouTube for: {query}"
            }
        except Exception as e:
            logger.error(f"Error searching YouTube: {e}")
            return {
                'success': False,
                'message': f"Failed to search YouTube: {str(e)}"
            }
    
    def take_screenshot(self, filename: str = None) -> Dict:
        """
        Take a screenshot
        
        Args:
            filename: Optional filename to save screenshot
            
        Returns:
            Dict with success status and file path
        """
        try:
            if not filename:
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"
            
            screenshot = pyautogui.screenshot()
            screenshot.save(filename)
            
            logger.info(f"Screenshot saved: {filename}")
            return {
                'success': True,
                'message': f"Screenshot saved as {filename}",
                'file_path': filename
            }
        except Exception as e:
            logger.error(f"Error taking screenshot: {e}")
            return {
                'success': False,
                'message': f"Failed to take screenshot: {str(e)}"
            }
    
    def open_folder(self, folder_path: str) -> Dict:
        """
        Open a folder in file explorer
        
        Args:
            folder_path: Path to the folder
            
        Returns:
            Dict with success status
        """
        try:
            if not os.path.isabs(folder_path):
                # Handle common folder names
                folder_map = {
                    'downloads': os.path.expanduser('~/Downloads'),
                    'documents': os.path.expanduser('~/Documents'),
                    'desktop': os.path.expanduser('~/Desktop'),
                    'pictures': os.path.expanduser('~/Pictures'),
                    'music': os.path.expanduser('~/Music'),
                    'videos': os.path.expanduser('~/Videos')
                }
                folder_path = folder_map.get(folder_path.lower(), folder_path)
            
            if os.path.exists(folder_path):
                if self.system == 'Windows':
                    os.startfile(folder_path)
                elif self.system == 'Darwin':
                    subprocess.run(['open', folder_path])
                else:
                    subprocess.run(['xdg-open', folder_path])
                
                logger.info(f"Opened folder: {folder_path}")
                return {
                    'success': True,
                    'message': f"Opened folder: {folder_path}"
                }
            else:
                return {
                    'success': False,
                    'message': f"Folder not found: {folder_path}"
                }
        except Exception as e:
            logger.error(f"Error opening folder: {e}")
            return {
                'success': False,
                'message': f"Failed to open folder: {str(e)}"
            }
    
    def create_file(self, filename: str, content: str = "") -> Dict:
        """
        Create a new file
        
        Args:
            filename: Name of the file to create
            content: Optional content to write to file
            
        Returns:
            Dict with success status
        """
        try:
            with open(filename, 'w') as f:
                f.write(content)
            
            logger.info(f"Created file: {filename}")
            return {
                'success': True,
                'message': f"Created file: {filename}"
            }
        except Exception as e:
            logger.error(f"Error creating file: {e}")
            return {
                'success': False,
                'message': f"Failed to create file: {str(e)}"
            }
    
    def set_volume(self, level: int) -> Dict:
        """
        Set system volume (Windows only)
        
        Args:
            level: Volume level (0-100)
            
        Returns:
            Dict with success status
        """
        if self.system != 'Windows':
            return {
                'success': False,
                'message': "Volume control only supported on Windows"
            }
        
        try:
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
            
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            
            # Convert 0-100 to 0.0-1.0
            volume_level = max(0, min(100, level)) / 100.0
            volume.SetMasterVolumeLevelScalar(volume_level, None)
            
            logger.info(f"Volume set to {level}%")
            return {
                'success': True,
                'message': f"Volume set to {level}%"
            }
        except Exception as e:
            logger.error(f"Error setting volume: {e}")
            return {
                'success': False,
                'message': f"Failed to set volume: {str(e)}"
            }
    
    def mute_system(self) -> Dict:
        """Mute system audio"""
        if self.system != 'Windows':
            return {
                'success': False,
                'message': "Mute only supported on Windows"
            }
        
        try:
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
            
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            
            volume.SetMute(1, None)
            
            logger.info("System muted")
            return {
                'success': True,
                'message': "System muted"
            }
        except Exception as e:
            logger.error(f"Error muting system: {e}")
            return {
                'success': False,
                'message': f"Failed to mute: {str(e)}"
            }
    
    def shutdown_system(self, confirm: bool = False) -> Dict:
        """
        Shutdown the system
        
        Args:
            confirm: Safety confirmation required
            
        Returns:
            Dict with success status
        """
        if not confirm:
            return {
                'success': False,
                'message': "Shutdown requires confirmation for safety"
            }
        
        try:
            if self.system == 'Windows':
                os.system("shutdown /s /t 1")
            elif self.system == 'Darwin':
                os.system("shutdown -h now")
            else:
                os.system("shutdown now")
            
            logger.info("System shutdown initiated")
            return {
                'success': True,
                'message': "System shutting down"
            }
        except Exception as e:
            logger.error(f"Error shutting down: {e}")
            return {
                'success': False,
                'message': f"Failed to shutdown: {str(e)}"
            }
    
    def restart_system(self, confirm: bool = False) -> Dict:
        """
        Restart the system
        
        Args:
            confirm: Safety confirmation required
            
        Returns:
            Dict with success status
        """
        if not confirm:
            return {
                'success': False,
                'message': "Restart requires confirmation for safety"
            }
        
        try:
            if self.system == 'Windows':
                os.system("shutdown /r /t 1")
            elif self.system == 'Darwin':
                os.system("shutdown -r now")
            else:
                os.system("reboot")
            
            logger.info("System restart initiated")
            return {
                'success': True,
                'message': "System restarting"
            }
        except Exception as e:
            logger.error(f"Error restarting: {e}")
            return {
                'success': False,
                'message': f"Failed to restart: {str(e)}"
            }
    
    def lock_system(self) -> Dict:
        """Lock the system"""
        try:
            if self.system == 'Windows':
                os.system("rundll32.exe user32.dll,LockWorkStation")
            elif self.system == 'Darwin':
                os.system("/System/Library/CoreServices/Menu\\ Extras/User.menu/Contents/Resources/CGSession -suspend")
            else:
                os.system("xdg-screensaver lock")
            
            logger.info("System locked")
            return {
                'success': True,
                'message': "System locked"
            }
        except Exception as e:
            logger.error(f"Error locking system: {e}")
            return {
                'success': False,
                'message': f"Failed to lock: {str(e)}"
            }
    
    def get_system_info(self) -> Dict:
        """Get system information"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            info = {
                'system': self.system,
                'cpu_percent': cpu_percent,
                'memory_percent': memory.percent,
                'memory_available': f"{memory.available / (1024**3):.2f} GB",
                'disk_used': f"{disk.used / (1024**3):.2f} GB",
                'disk_free': f"{disk.free / (1024**3):.2f} GB",
                'disk_percent': disk.percent
            }
            
            return {
                'success': True,
                'message': "System information retrieved",
                'data': info
            }
        except Exception as e:
            logger.error(f"Error getting system info: {e}")
            return {
                'success': False,
                'message': f"Failed to get system info: {str(e)}"
            }
    
    def type_text(self, text: str) -> Dict:
        """
        Type text using keyboard
        
        Args:
            text: Text to type
            
        Returns:
            Dict with success status
        """
        try:
            pyautogui.typewrite(text)
            logger.info(f"Typed text: {text[:50]}...")
            return {
                'success': True,
                'message': f"Typed: {text[:50]}..."
            }
        except Exception as e:
            logger.error(f"Error typing text: {e}")
            return {
                'success': False,
                'message': f"Failed to type: {str(e)}"
            }
    
    def press_key(self, key: str) -> Dict:
        """
        Press a keyboard key
        
        Args:
            key: Key to press (e.g., 'enter', 'space', 'ctrl+c')
            
        Returns:
            Dict with success status
        """
        try:
            pyautogui.press(key)
            logger.info(f"Pressed key: {key}")
            return {
                'success': True,
                'message': f"Pressed: {key}"
            }
        except Exception as e:
            logger.error(f"Error pressing key: {e}")
            return {
                'success': False,
                'message': f"Failed to press key: {str(e)}"
            }
