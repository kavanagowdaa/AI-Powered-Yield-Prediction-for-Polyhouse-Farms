import speech_recognition as sr
import pyttsx3
import threading
import time
import os
import tempfile
import requests
import json
from gtts import gTTS
import pygame
import io
import wave
import pyaudio
import numpy as np
from typing import Optional, Callable
import warnings
warnings.filterwarnings('ignore')

class EnhancedVoiceAssistant:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.tts_engine = pyttsx3.init()
        self.is_listening = False
        self.is_speaking = False
        self.voice_enabled = True
        self.language = 'en'
        self.audio_queue = []
        
        # Initialize pygame for audio playback
        try:
            pygame.mixer.init()
        except:
            print("Pygame mixer not available, using fallback audio")
        
        self.setup_tts()
        self.setup_microphone()
    
    def setup_tts(self):
        """Setup text-to-speech engine with multiple options"""
        try:
            voices = self.tts_engine.getProperty('voices')
            
            # Try to set a female voice if available
            for voice in voices:
                if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                    self.tts_engine.setProperty('voice', voice.id)
                    break
            
            # Set speech properties
            self.tts_engine.setProperty('rate', 150)
            self.tts_engine.setProperty('volume', 0.8)
            
            print("✅ TTS engine initialized successfully")
        except Exception as e:
            print(f"⚠️ TTS setup warning: {e}")
            self.voice_enabled = False
    
    def setup_microphone(self):
        """Setup microphone with noise adjustment"""
        try:
            with self.microphone as source:
                print("🎤 Adjusting for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
                print("✅ Microphone setup completed")
        except Exception as e:
            print(f"⚠️ Microphone setup warning: {e}")
    
    def listen_with_timeout(self, timeout=5, phrase_time_limit=10):
        """Listen to microphone input with timeout"""
        if not self.voice_enabled:
            return "Voice input not available"
        
        try:
            with self.microphone as source:
                print("🎤 Listening...")
                self.is_listening = True
                
                # Listen with timeout and phrase limit
                audio = self.recognizer.listen(
                    source, 
                    timeout=timeout, 
                    phrase_time_limit=phrase_time_limit
                )
                
                print("🔄 Processing speech...")
                self.is_listening = False
                
                # Recognize speech using Google Speech Recognition
                text = self.recognizer.recognize_google(audio, language=self.language)
                print(f"✅ Recognized: {text}")
                return text
                
        except sr.WaitTimeoutError:
            self.is_listening = False
            return "No speech detected within timeout"
        except sr.UnknownValueError:
            self.is_listening = False
            return "Could not understand the audio"
        except sr.RequestError as e:
            self.is_listening = False
            return f"Speech recognition service error: {e}"
        except Exception as e:
            self.is_listening = False
            return f"Voice input error: {e}"
    
    def speak_text(self, text, use_gtts=True):
        """Convert text to speech with multiple options"""
        if not text or not self.voice_enabled:
            return
        
        try:
            self.is_speaking = True
            
            if use_gtts:
                # Use Google Text-to-Speech for better quality
                self.speak_with_gtts(text)
            else:
                # Use pyttsx3 for offline speech
                self.speak_with_pyttsx3(text)
            
            self.is_speaking = False
            
        except Exception as e:
            print(f"⚠️ Speech synthesis error: {e}")
            self.is_speaking = False
    
    def speak_with_gtts(self, text):
        """Use Google Text-to-Speech for high-quality audio"""
        try:
            # Language mapping
            lang_map = {
                'en': 'en',
                'hi': 'hi',
                'kn': 'kn',
                'te': 'te',
                'ta': 'ta'
            }
            
            lang = lang_map.get(self.language, 'en')
            
            # Create TTS object
            tts = gTTS(text=text, lang=lang, slow=False)
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                tts.save(tmp_file.name)
                
                # Play audio using pygame
                try:
                    pygame.mixer.music.load(tmp_file.name)
                    pygame.mixer.music.play()
                    
                    # Wait for playback to complete
                    while pygame.mixer.music.get_busy():
                        time.sleep(0.1)
                        
                except:
                    # Fallback to pyttsx3 if pygame fails
                    self.speak_with_pyttsx3(text)
                
                # Clean up temporary file
                os.unlink(tmp_file.name)
                
        except Exception as e:
            print(f"⚠️ gTTS error: {e}")
            # Fallback to pyttsx3
            self.speak_with_pyttsx3(text)
    
    def speak_with_pyttsx3(self, text):
        """Use pyttsx3 for offline speech synthesis"""
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            print(f"⚠️ pyttsx3 error: {e}")
    
    def set_language(self, language):
        """Set the language for speech recognition and synthesis"""
        self.language = language
        print(f"🌍 Language set to: {language}")
    
    def voice_chat_loop(self, callback_function):
        """Continuous voice chat loop"""
        print("🎙️ Starting voice chat loop...")
        print("Say 'stop' to exit voice chat")
        
        while True:
            try:
                # Listen for input
                user_input = self.listen_with_timeout(timeout=5, phrase_time_limit=10)
                
                if user_input == "No speech detected within timeout":
                    continue
                
                if user_input.lower() in ['stop', 'exit', 'quit', 'bye']:
                    self.speak_text("Goodbye! Have a great day!")
                    break
                
                # Process input with callback function
                response = callback_function(user_input)
                
                # Speak response
                self.speak_text(response)
                
            except KeyboardInterrupt:
                print("\n🛑 Voice chat interrupted")
                break
            except Exception as e:
                print(f"⚠️ Voice chat error: {e}")
                continue
    
    def record_audio(self, duration=5):
        """Record audio for a specified duration"""
        try:
            # Audio parameters
            CHUNK = 1024
            FORMAT = pyaudio.paInt16
            CHANNELS = 1
            RATE = 44100
            
            # Initialize PyAudio
            p = pyaudio.PyAudio()
            
            # Open stream
            stream = p.open(format=FORMAT,
                          channels=CHANNELS,
                          rate=RATE,
                          input=True,
                          frames_per_buffer=CHUNK)
            
            print(f"🎤 Recording for {duration} seconds...")
            frames = []
            
            # Record audio
            for i in range(0, int(RATE / CHUNK * duration)):
                data = stream.read(CHUNK)
                frames.append(data)
            
            print("✅ Recording completed")
            
            # Stop and close stream
            stream.stop_stream()
            stream.close()
            p.terminate()
            
            # Save audio to file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_file:
                wf = wave.open(tmp_file.name, 'wb')
                wf.setnchannels(CHANNELS)
                wf.setsampwidth(p.get_sample_size(FORMAT))
                wf.setframerate(RATE)
                wf.writeframes(b''.join(frames))
                wf.close()
                
                return tmp_file.name
                
        except Exception as e:
            print(f"⚠️ Audio recording error: {e}")
            return None
    
    def transcribe_audio_file(self, audio_file_path):
        """Transcribe audio from file"""
        try:
            with sr.AudioFile(audio_file_path) as source:
                audio = self.recognizer.record(source)
                text = self.recognizer.recognize_google(audio, language=self.language)
                return text
        except Exception as e:
            print(f"⚠️ Audio transcription error: {e}")
            return None
    
    def get_voice_status(self):
        """Get current voice assistant status"""
        return {
            'voice_enabled': self.voice_enabled,
            'is_listening': self.is_listening,
            'is_speaking': self.is_speaking,
            'language': self.language
        }
    
    def test_voice_system(self):
        """Test the voice system"""
        print("🧪 Testing voice system...")
        
        # Test speech recognition
        print("1. Testing speech recognition...")
        test_input = self.listen_with_timeout(timeout=3)
        print(f"   Result: {test_input}")
        
        # Test speech synthesis
        print("2. Testing speech synthesis...")
        self.speak_text("Voice system test successful!")
        
        print("✅ Voice system test completed")

# Enhanced chatbot with voice integration
class VoiceEnabledChatbot:
    def __init__(self):
        self.voice_assistant = EnhancedVoiceAssistant()
        self.chat_history = []
        
        # Enhanced responses with more context
        self.responses = {
            "en": {
                "greeting": "Hello! I'm your AI farming assistant. I can help you with plant identification, yield prediction, harvest timing, disease diagnosis, and weather advice. How can I assist you today?",
                "plant_analysis": "I can help you identify plants and diagnose diseases. Please upload an image of your plant, and I'll analyze it using advanced computer vision technology. I can identify rice, tomatoes, cucumbers, bell peppers, lettuce, and spinach with high accuracy.",
                "yield_prediction": "I can predict crop yields based on various factors including crop type, planting date, area, plant density, soil quality, and weather conditions. I have data for rice, tomatoes, cucumbers, bell peppers, lettuce, and spinach. What crop are you growing?",
                "harvest_timing": "I can help you determine the best harvest time for your crops. I'll consider the crop type, planting date, growing period, and optimal conditions to give you accurate harvest predictions.",
                "disease_help": "I can identify plant diseases and suggest treatments. I can detect common diseases like rice blast, tomato blight, cucumber downy mildew, and many others. Upload an image or describe the symptoms.",
                "weather_advice": "I can provide weather-based farming advice including watering schedules, protection measures, and optimal growing conditions. I'll analyze current weather and give you actionable recommendations.",
                "general_help": "I'm your comprehensive AI farming assistant! I can help with plant identification using computer vision, yield prediction with economic analysis, harvest timing optimization, disease and pest diagnosis, weather-based farming advice, and multilingual support in 5 languages.",
                "unknown": "I'm not sure about that specific question. I can help you with plant identification, yield prediction, harvest timing, disease diagnosis, weather advice, or general farming questions. Could you please rephrase your question?"
            },
            "hi": {
                "greeting": "नमस्ते! मैं आपका AI कृषि सहायक हूं। मैं पौधों की पहचान, पैदावार अनुमान, कटाई का समय, रोग निदान और मौसम सलाह में मदद कर सकता हूं। आज मैं आपकी कैसे मदद कर सकता हूं?",
                "plant_analysis": "मैं पौधों की पहचान और रोगों का निदान करने में मदद कर सकता हूं। कृपया अपने पौधे की एक छवि अपलोड करें, और मैं इसे उन्नत कंप्यूटर विज़न तकनीक का उपयोग करके विश्लेषण करूंगा।",
                "yield_prediction": "मैं विभिन्न कारकों के आधार पर फसल की पैदावार का अनुमान लगा सकता हूं। मेरे पास चावल, टमाटर, खीरा, शिमला मिर्च, सलाद और पालक के लिए डेटा है। आप कौन सी फसल उगा रहे हैं?",
                "harvest_timing": "मैं आपकी फसलों के लिए सबसे अच्छा कटाई का समय निर्धारित करने में मदद कर सकता हूं।",
                "disease_help": "मैं पौधों के रोगों की पहचान कर सकता हूं और उपचार सुझा सकता हूं।",
                "weather_advice": "मैं मौसम आधारित कृषि सलाह प्रदान कर सकता हूं।",
                "general_help": "मैं आपका व्यापक AI कृषि सहायक हूं! मैं कंप्यूटर विज़न का उपयोग करके पौधों की पहचान, आर्थिक विश्लेषण के साथ पैदावार अनुमान, कटाई समय अनुकूलन, रोग और कीट निदान, मौसम आधारित कृषि सलाह, और 5 भाषाओं में बहुभाषी समर्थन में मदद कर सकता हूं।",
                "unknown": "मुझे उस विशिष्ट प्रश्न के बारे में निश्चित नहीं है। मैं पौधों की पहचान, पैदावार अनुमान, कटाई का समय, रोग निदान, मौसम सलाह, या सामान्य कृषि प्रश्नों में मदद कर सकता हूं। क्या आप कृपया अपना प्रश्न फिर से बता सकते हैं?"
            },
            "kn": {
                "greeting": "ನಮಸ್ಕಾರ! ನಾನು ನಿಮ್ಮ AI ಕೃಷಿ ಸಹಾಯಕ. ನಾನು ಸಸ್ಯಗಳನ್ನು ಗುರುತಿಸುವಿಕೆ, ಇಳುವರಿ ಊಹೆ, ಕೊಯ್ಲಿನ ಸಮಯ, ರೋಗ ನಿರ್ಣಯ ಮತ್ತು ಹವಾಮಾನ ಸಲಹೆಗಳಲ್ಲಿ ಸಹಾಯ ಮಾಡಬಹುದು. ಇಂದು ನಾನು ನಿಮಗೆ ಹೇಗೆ ಸಹಾಯ ಮಾಡಬಹುದು?",
                "plant_analysis": "ನಾನು ಸಸ್ಯಗಳನ್ನು ಗುರುತಿಸಲು ಮತ್ತು ರೋಗಗಳನ್ನು ರೋಗನಿರ್ಣಯ ಮಾಡಲು ಸಹಾಯ ಮಾಡಬಹುದು. ದಯವಿಟ್ಟು ನಿಮ್ಮ ಸಸ್ಯದ ಚಿತ್ರವನ್ನು ಅಪ್ಲೋಡ್ ಮಾಡಿ, ಮತ್ತು ನಾನು ಅದನ್ನು ಅತ್ಯಾಧುನಿಕ ಕಂಪ್ಯೂಟರ್ ವಿಷನ್ ತಂತ್ರಜ್ಞಾನವನ್ನು ಬಳಸಿ ವಿಶ್ಲೇಷಿಸುತ್ತೇನೆ.",
                "yield_prediction": "ನಾನು ವಿವಿಧ ಅಂಶಗಳ ಆಧಾರದ ಮೇಲೆ ಬೆಳೆಗಳ ಇಳುವರಿಯನ್ನು ಊಹಿಸಬಹುದು. ನನ್ನ ಬಳಿ ಅಕ್ಕಿ, ಟೊಮ್ಯಾಟೊ, ಸೌತೆಕಾಯಿ, ಬೆಲ್ ಪೆಪ್ಪರ್, ಲೆಟ್ಯೂಸ್ ಮತ್ತು ಪಾಲಕ್ ಗಳಿಗೆ ಡೇಟಾ ಇದೆ. ನೀವು ಯಾವ ಬೆಳೆಯನ್ನು ಬೆಳೆಸುತ್ತಿದ್ದೀರಿ?",
                "harvest_timing": "ನಿಮ್ಮ ಬೆಳೆಗಳಿಗೆ ಅತ್ಯುತ್ತಮ ಕೊಯ್ಲಿನ ಸಮಯವನ್ನು ನಿರ್ಧರಿಸಲು ನಾನು ಸಹಾಯ ಮಾಡಬಹುದು.",
                "disease_help": "ನಾನು ಸಸ್ಯ ರೋಗಗಳನ್ನು ಗುರುತಿಸಬಹುದು ಮತ್ತು ಚಿಕಿತ್ಸೆಗಳನ್ನು ಸೂಚಿಸಬಹುದು.",
                "weather_advice": "ನಾನು ಹವಾಮಾನ ಆಧಾರಿತ ಕೃಷಿ ಸಲಹೆಗಳನ್ನು ಒದಗಿಸಬಹುದು.",
                "general_help": "ನಾನು ನಿಮ್ಮ ಸಮಗ್ರ AI ಕೃಷಿ ಸಹಾಯಕ! ನಾನು ಕಂಪ್ಯೂಟರ್ ವಿಷನ್ ಬಳಸಿ ಸಸ್ಯ ಗುರುತಿಸುವಿಕೆ, ಆರ್ಥಿಕ ವಿಶ್ಲೇಷಣೆಯೊಂದಿಗೆ ಇಳುವರಿ ಊಹೆ, ಕೊಯ್ಲು ಸಮಯ ಅನುಕೂಲತೆ, ರೋಗ ಮತ್ತು ಕೀಟ ನಿರ್ಣಯ, ಹವಾಮಾನ ಆಧಾರಿತ ಕೃಷಿ ಸಲಹೆ, ಮತ್ತು 5 ಭಾಷೆಗಳಲ್ಲಿ ಬಹುಭಾಷಾ ಬೆಂಬಲದಲ್ಲಿ ಸಹಾಯ ಮಾಡಬಹುದು.",
                "unknown": "ಆ ನಿರ್ದಿಷ್ಟ ಪ್ರಶ್ನೆಯ ಬಗ್ಗೆ ನನಗೆ ಖಚಿತವಾಗಿ ತಿಳಿದಿಲ್ಲ. ನಾನು ಸಸ್ಯ ಗುರುತಿಸುವಿಕೆ, ಇಳುವರಿ ಊಹೆ, ಕೊಯ್ಲಿನ ಸಮಯ, ರೋಗ ನಿರ್ಣಯ, ಹವಾಮಾನ ಸಲಹೆ, ಅಥವಾ ಸಾಮಾನ್ಯ ಕೃಷಿ ಪ್ರಶ್ನೆಗಳಲ್ಲಿ ಸಹಾಯ ಮಾಡಬಹುದು. ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಮತ್ತೆ ಹೇಳಬಹುದೇ?"
            },
            "te": {
                "greeting": "నమస్కారం! నేను మీ AI వ్యవసాయ సహాయకుడిని. నేను మొక్కలను గుర్తించడం, దిగుబడి అంచనా, కోత సమయం, వ్యాధి నిర్ణయం మరియు వాతావరణ సలహాలలో సహాయపడగలను. ఈరోజు నేను మీకు ఎలా సహాయపడగలను?",
                "plant_analysis": "నేను మొక్కలను గుర్తించడం మరియు వ్యాధులను నిర్ధారించడంలో సహాయపడగలను. దయచేసి మీ మొక్క యొక్క చిత్రాన్ని అప్లోడ్ చేయండి, మరియు నేను దానిని అధునాతన కంప్యూటర్ విజన్ సాంకేతికతను ఉపయోగించి విశ్లేషిస్తాను.",
                "yield_prediction": "నేను వివిధ అంశాల ఆధారంగా పంటల దిగుబడిని అంచనా వేయగలను. నా వద్ద బియ్యం, టమాట, దోసకాయ, బెల్ పెప్పర్, లెట్యూస్ మరియు పాలకూరలకు డేటా ఉంది. మీరు ఏ పంటను పండిస్తున్నారు?",
                "harvest_timing": "మీ పంటలకు అత్యుత్తమ కోత సమయాన్ని నిర్ణయించడంలో నేను సహాయపడగలను.",
                "disease_help": "నేను మొక్కల వ్యాధులను గుర్తించగలను మరియు చికిత్సలను సూచించగలను.",
                "weather_advice": "నేను వాతావరణ ఆధారిత వ్యవసాయ సలహాలను అందించగలను.",
                "general_help": "నేను మీ సమగ్ర AI వ్యవసాయ సహాయకుడిని! నేను కంప్యూటర్ విజన్ ఉపయోగించి మొక్కలను గుర్తించడం, ఆర్థిక విశ్లేషణతో దిగుబడి అంచనా, కోత సమయం అనుకూలత, వ్యాధి మరియు కీటక నిర్ణయం, వాతావరణ ఆధారిత వ్యవసాయ సలహా, మరియు 5 భాషలలో బహుభాషా మద్దతులో సహాయపడగలను.",
                "unknown": "ఆ నిర్దిష్ట ప్రశ్న గురించి నాకు ఖచ్చితంగా తెలియదు. నేను మొక్కలను గుర్తించడం, దిగుబడి అంచనా, కోత సమయం, వ్యాధి నిర్ణయం, వాతావరణ సలహా, లేదా సాధారణ వ్యవసాయ ప్రశ్నలలో సహాయపడగలను. దయచేసి మీ ప్రశ్నను మళ్లీ చెప్పగలరా?"
            },
            "ta": {
                "greeting": "வணக்கம்! நான் உங்கள் AI விவசாய உதவியாளர். நான் தாவரங்களை அடையாளம் காணுதல், விளைச்சல் கணிப்பு, அறுவடை நேரம், நோய் நோயறிதல் மற்றும் வானிலை ஆலோசனைகளில் உதவ முடியும். இன்று நான் உங்களுக்கு எப்படி உதவ முடியும்?",
                "plant_analysis": "நான் தாவரங்களை அடையாளம் காணவும் நோய்களை நோயறிதல் செய்யவும் உதவ முடியும். தயவுசெய்து உங்கள் தாவரத்தின் படத்தை பதிவேற்றவும், மற்றும் நான் அதை மேம்பட்ட கணினி பார்வை தொழில்நுட்பத்தைப் பயன்படுத்தி பகுப்பாய்வு செய்வேன்.",
                "yield_prediction": "நான் பல்வேறு காரணிகளின் அடிப்படையில் பயிர் விளைச்சலை கணிக்க முடியும். என்னிடம் அரிசி, தக்காளி, வெள்ளரி, பெல் பெப்பர், லெட்டியூஸ் மற்றும் கீரைக்கு தரவு உள்ளது. நீங்கள் எந்த பயிரை வளர்க்கிறீர்கள்?",
                "harvest_timing": "உங்கள் பயிர்களுக்கு சிறந்த அறுவடை நேரத்தை தீர்மானிக்க நான் உதவ முடியும்.",
                "disease_help": "நான் தாவர நோய்களை அடையாளம் காணவும் சிகிச்சைகளை பரிந்துரைக்கவும் முடியும்.",
                "weather_advice": "நான் வானிலை அடிப்படையிலான விவசாய ஆலோசனைகளை வழங்க முடியும்.",
                "general_help": "நான் உங்கள் விரிவான AI விவசாய உதவியாளர்! நான் கணினி பார்வையைப் பயன்படுத்தி தாவரங்களை அடையாளம் காணுதல், பொருளாதார பகுப்பாய்வுடன் விளைச்சல் கணிப்பு, அறுவடை நேரம் மேம்படுத்தல், நோய் மற்றும் பூச்சி நோயறிதல், வானிலை அடிப்படையிலான விவசாய ஆலோசனை, மற்றும் 5 மொழிகளில் பலமொழி ஆதரவில் உதவ முடியும்.",
                "unknown": "அந்த குறிப்பிட்ட கேள்வியைப் பற்றி எனக்கு உறுதியாகத் தெரியவில்லை. நான் தாவரங்களை அடையாளம் காணுதல், விளைச்சல் கணிப்பு, அறுவடை நேரம், நோய் நோயறிதல், வானிலை ஆலோசனை, அல்லது பொதுவான விவசாய கேள்விகளில் உதவ முடியும். தயவுசெய்து உங்கள் கேள்வியை மீண்டும் கூறலாமா?"
            }
        }
    
    def detect_language(self, text):
        """Detect language from text"""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['hello', 'hi', 'help', 'plant', 'crop', 'yield']):
            return 'en'
        elif any(word in text_lower for word in ['नमस्ते', 'मदद', 'पौधा', 'फसल']):
            return 'hi'
        elif any(word in text_lower for word in ['ನಮಸ್ಕಾರ', 'ಸಹಾಯ', 'ಸಸ್ಯ', 'ಬೆಳೆ']):
            return 'kn'
        elif any(word in text_lower for word in ['నమస్కారం', 'సహాయం', 'మొక్క', 'పంట']):
            return 'te'
        elif any(word in text_lower for word in ['வணக்கம்', 'உதவி', 'தாவரம்', 'பயிர்']):
            return 'ta'
        else:
            return 'en'
    
    def get_response(self, message, language="auto"):
        """Get chatbot response"""
        if not message:
            return "Please enter a message."
        
        # Detect language if not specified
        if language == "auto":
            language = self.detect_language(message)
        
        # Set voice assistant language
        self.voice_assistant.set_language(language)
        
        # Get responses for the detected language
        responses = self.responses.get(language, self.responses["en"])
        
        # Convert message to lowercase for matching
        message_lower = message.lower()
        
        # Determine response based on message content
        if any(word in message_lower for word in ["hello", "hi", "greeting", "नमस्ते", "ನಮಸ್ಕಾರ", "నమస్కారం", "வணக்கம்"]):
            response = responses["greeting"]
        elif any(word in message_lower for word in ["plant", "identify", "analysis", "image", "पौधा", "ಸಸ್ಯ", "మొక్క", "தாவரம்"]):
            response = responses["plant_analysis"]
        elif any(word in message_lower for word in ["yield", "production", "crop", "फसल", "ಬೆಳೆ", "పంట", "பயிர்"]):
            response = responses["yield_prediction"]
        elif any(word in message_lower for word in ["harvest", "harvesting", "कटाई", "ಕೊಯ್ಲು", "కోత", "அறுவடை"]):
            response = responses["harvest_timing"]
        elif any(word in message_lower for word in ["disease", "sick", "problem", "रोग", "ರೋಗ", "వ్యాధి", "நோய்"]):
            response = responses["disease_help"]
        elif any(word in message_lower for word in ["weather", "rain", "sun", "मौसम", "ಹವಾಮಾನ", "వాతావరణం", "வானிலை"]):
            response = responses["weather_advice"]
        elif any(word in message_lower for word in ["help", "assist", "मदद", "ಸಹಾಯ", "సహాయం", "உதவி"]):
            response = responses["general_help"]
        else:
            response = responses["unknown"]
        
        # Add language-specific context
        if language != "en":
            response += f"\n\n🌍 **Language**: {language.upper()}"
        
        # Store in chat history
        self.chat_history.append({
            'user': message,
            'bot': response,
            'language': language,
            'timestamp': time.time()
        })
        
        return response
    
    def voice_chat(self, message, language="auto"):
        """Voice-enabled chat"""
        # Get text response
        text_response = self.get_response(message, language)
        
        # Convert to speech
        self.voice_assistant.speak_text(text_response)
        
        return text_response
    
    def start_voice_chat_session(self):
        """Start a continuous voice chat session"""
        print("🎙️ Starting voice chat session...")
        print("Say 'stop' to exit")
        
        def chat_callback(user_input):
            return self.get_response(user_input)
        
        self.voice_assistant.voice_chat_loop(chat_callback)
    
    def test_voice_system(self):
        """Test the voice system"""
        print("🧪 Testing voice-enabled chatbot...")
        
        # Test voice recognition
        print("1. Testing voice recognition...")
        test_input = self.voice_assistant.listen_with_timeout(timeout=3)
        print(f"   Voice input: {test_input}")
        
        # Test chatbot response
        if test_input and test_input != "No speech detected within timeout":
            response = self.get_response(test_input)
            print(f"   Chatbot response: {response}")
            
            # Test voice output
            print("2. Testing voice output...")
            self.voice_assistant.speak_text(response)
        
        print("✅ Voice chatbot test completed")

# Example usage
if __name__ == "__main__":
    # Initialize voice-enabled chatbot
    chatbot = VoiceEnabledChatbot()
    
    # Test the system
    chatbot.test_voice_system()
    
    # Start voice chat session
    # chatbot.start_voice_chat_session()
