import asyncio
import os
import sys
import re
import time

# Fix for Windows asyncio event loop
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Try to import edge_tts and gtts
try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False
    print("Warning: edge-tts not available")

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False
    print("Warning: gTTS not available")

# Voice mapping for edge-tts (using female voices for consistency)
EDGE_VOICES = {
    # Indian Languages
    "English": "en-US-AriaNeural",
    "Hindi": "hi-IN-SwaraNeural",
    "Tamil": "ta-IN-PallaviNeural",
    "Telugu": "te-IN-ShrutiNeural",
    "Malayalam": "ml-IN-SobhanaNeural",
    "Kannada": "kn-IN-SapnaNeural",
    "Bengali": "bn-IN-TanishaaNeural",
    "Marathi": "mr-IN-AarohiNeural",
    "Gujarati": "gu-IN-DhwaniNeural",
    "Punjabi": "pa-IN-VaaniNeural",
    "Urdu": "ur-IN-GulNeural",
    # European Languages
    "Spanish": "es-ES-ElviraNeural",
    "French": "fr-FR-DeniseNeural",
    "German": "de-DE-KatjaNeural",
    "Italian": "it-IT-ElsaNeural",
    "Portuguese": "pt-BR-FranciscaNeural",
    "Dutch": "nl-NL-ColetteNeural",
    "Russian": "ru-RU-SvetlanaNeural",
    "Polish": "pl-PL-ZofiaNeural",
    "Japanese": "ja-JP-NanamiNeural",
    "Chinese": "zh-CN-XiaoxiaoNeural",
    "Korean": "ko-KR-SunHiNeural",
    "Arabic": "ar-SA-ZariyahNeural",
    "Turkish": "tr-TR-EmelNeural",
}

# gTTS language codes
GTTS_LANGS = {
    "English": "en",
    "Hindi": "hi",
    "Tamil": "ta",
    "Telugu": "te",
    "Malayalam": "ml",
    "Kannada": "kn",
    "Bengali": "bn",
    "Marathi": "mr",
    "Gujarati": "gu",
    "Punjabi": "pa",
    "Urdu": "ur",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Italian": "it",
    "Portuguese": "pt",
    "Dutch": "nl",
    "Russian": "ru",
    "Polish": "pl",
    "Japanese": "ja",
    "Chinese": "zh-CN",
    "Korean": "ko",
    "Arabic": "ar",
    "Turkish": "tr",
    "Thai": "th",
    "Vietnamese": "vi",
    "Indonesian": "id",
}

def sanitize_text(text):
    """Clean text for TTS processing"""
    if not text:
        return ""
    
    # Remove markdown formatting
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    text = re.sub(r'```[\s\S]*?```', '', text)
    text = re.sub(r'`(.+?)`', r'\1', text)
    
    # Remove emojis and special characters
    text = re.sub(r'[⚠️🔴●⚜️🎙️➤🔄✓📝🌐🙏💎✨]', '', text)
    text = re.sub(r'[\u200b\u200c\u200d\ufeff]', '', text)
    
    # Limit text length
    MAX_LENGTH = 3000
    if len(text) > MAX_LENGTH:
        text = text[:MAX_LENGTH] + "..."
    
    return text.strip()

def text_to_speech_gtts(text, language, output_file):
    """Use gTTS (Google Text-to-Speech) - More reliable"""
    try:
        clean_text = sanitize_text(text)
        if not clean_text:
            return None
            
        lang_code = GTTS_LANGS.get(language, "en")
        print(f"gTTS: language={language}, code={lang_code}")
        
        tts = gTTS(text=clean_text, lang=lang_code, slow=False)
        tts.save(output_file)
        print(f"gTTS Success: {output_file}")
        return output_file
    except Exception as e:
        print(f"gTTS Error: {e}")
        return None

async def text_to_speech_edge_async(text, language, output_file):
    """Use edge-tts (Microsoft Neural voices)"""
    voice = EDGE_VOICES.get(language, "en-US-AriaNeural")
    clean_text = sanitize_text(text)
    
    if not clean_text:
        return None
    
    communicate = edge_tts.Communicate(clean_text, voice)
    await asyncio.wait_for(communicate.save(output_file), timeout=30)
    return output_file

def text_to_speech_edge(text, language, output_file):
    """Wrapper for edge-tts with timeout"""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(
                text_to_speech_edge_async(text, language, output_file)
            )
            if result:
                print(f"edge-tts Success: {output_file}")
            return result
        finally:
            loop.close()
    except asyncio.TimeoutError:
        print("edge-tts Timeout!")
        return None
    except Exception as e:
        print(f"edge-tts Error: {e}")
        return None

def text_to_speech(text, language="English", output_file="output.mp3"):
    """Main TTS function with fallback"""
    print(f"TTS Request: language={language}, file={output_file}")
    
    # Try gTTS first (more reliable)
    if GTTS_AVAILABLE:
        result = text_to_speech_gtts(text, language, output_file)
        if result:
            return result
        print("gTTS failed, trying edge-tts...")
    
    # Fallback to edge-tts
    if EDGE_TTS_AVAILABLE:
        result = text_to_speech_edge(text, language, output_file)
        if result:
            return result
    
    print("All TTS methods failed!")
    return None

