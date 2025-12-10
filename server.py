from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import tempfile
from dotenv import load_dotenv
from modules import llm, transcriber, tts, rag
import uuid
import logging
from logging.handlers import RotatingFileHandler
import time

load_dotenv()

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'uploads')
app.config['STATIC_FOLDER'] = os.getenv('STATIC_FOLDER', 'static')
app.config['PDF_FOLDER'] = os.getenv('PDF_FOLDER', 'pdfs')
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create necessary directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['PDF_FOLDER'], exist_ok=True)
os.makedirs(os.path.join(app.config['STATIC_FOLDER'], 'audio'), exist_ok=True)
os.makedirs('logs', exist_ok=True)

# Configure logging for production
if not app.debug:
    file_handler = RotatingFileHandler(
        os.getenv('LOG_FILE', 'logs/voice_bot.log'),
        maxBytes=10240000,
        backupCount=10
    )
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(getattr(logging, os.getenv('LOG_LEVEL', 'INFO')))
    app.logger.addHandler(file_handler)
    app.logger.setLevel(getattr(logging, os.getenv('LOG_LEVEL', 'INFO')))
    app.logger.info('Voice Bot startup')

# Optional: CORS configuration for production
CORS_ENABLED = os.getenv('CORS_ENABLED', 'false').lower() == 'true'
if CORS_ENABLED:
    try:
        from flask_cors import CORS
        CORS(app, resources={
            r"/api/*": {
                "origins": os.getenv('CORS_ORIGINS', '*').split(','),
                "methods": ["GET", "POST"],
                "allow_headers": ["Content-Type"]
            }
        })
        app.logger.info('CORS enabled')
    except ImportError:
        app.logger.warning('flask-cors not installed, CORS not enabled')

# Optional: Rate limiting for production
RATE_LIMIT_ENABLED = os.getenv('RATE_LIMIT_ENABLED', 'false').lower() == 'true'
if RATE_LIMIT_ENABLED:
    try:
        from flask_limiter import Limiter
        from flask_limiter.util import get_remote_address
        
        limiter = Limiter(
            app=app,
            key_func=get_remote_address,
            default_limits=[
                f"{os.getenv('RATE_LIMIT_PER_DAY', '200')} per day",
                f"{os.getenv('RATE_LIMIT_PER_HOUR', '50')} per hour"
            ],
            storage_uri=os.getenv('REDIS_URL', 'memory://')
        )
        app.logger.info('Rate limiting enabled')
    except ImportError:
        app.logger.warning('flask-limiter not installed, rate limiting not enabled')

# Optional: Sentry error tracking
SENTRY_DSN = os.getenv('SENTRY_DSN')
if SENTRY_DSN:
    try:
        import sentry_sdk
        from sentry_sdk.integrations.flask import FlaskIntegration
        
        sentry_sdk.init(
            dsn=SENTRY_DSN,
            integrations=[FlaskIntegration()],
            traces_sample_rate=1.0,
            environment=os.getenv('FLASK_ENV', 'production')
        )
        app.logger.info('Sentry error tracking enabled')
    except ImportError:
        app.logger.warning('sentry-sdk not installed, error tracking not enabled')

# Store API Key
API_KEY = os.getenv("GOOGLE_API_KEY")

# Initialize PDFs on startup
print("\n" + "="*60)
print("🚀 Starting Voice Bot Server...")
print("="*60)

if API_KEY:
    print("✅ API Key loaded from environment")
    print("📚 Initializing PDFs from 'pdfs' folder...")
    success, message = rag.initialize_pdfs_from_folder(API_KEY)
    if success:
        print(f"✅ SUCCESS: {message}")
    else:
        print(f"⚠️  WARNING: {message}")
else:
    print("⚠️  WARNING: GOOGLE_API_KEY not found in .env file")
    print("   Please set your API key in the .env file or via the web interface")

print("="*60 + "\n")

# Language detection from text using Unicode script patterns
import re

def detect_language_from_text(text):
    """Detect language from text based on Unicode script patterns"""
    if not text:
        return None
    
    # Script detection patterns (Unicode ranges)
    patterns = {
        'Tamil': r'[\u0B80-\u0BFF]',
        'Hindi': r'[\u0900-\u097F]',
        'Telugu': r'[\u0C00-\u0C7F]',
        'Malayalam': r'[\u0D00-\u0D7F]',
        'Kannada': r'[\u0C80-\u0CFF]',
        'Bengali': r'[\u0980-\u09FF]',
        'Gujarati': r'[\u0A80-\u0AFF]',
        'Punjabi': r'[\u0A00-\u0A7F]',
        'Odia': r'[\u0B00-\u0B7F]',
        'Japanese': r'[\u3040-\u30FF\u4E00-\u9FAF]',
        'Chinese': r'[\u4E00-\u9FFF]',
        'Korean': r'[\uAC00-\uD7AF\u1100-\u11FF]',
        'Thai': r'[\u0E00-\u0E7F]',
        'Arabic': r'[\u0600-\u06FF]',
        'Hebrew': r'[\u0590-\u05FF]',
        'Russian': r'[\u0400-\u04FF]',
        'Greek': r'[\u0370-\u03FF]',
    }
    
    for language, pattern in patterns.items():
        if re.search(pattern, text):
            return language
    
    return None  # Default: don't override, keep what was sent



@app.route('/')
def index():
    """Main web interface"""
    return render_template('index.html')

@app.route('/v3')
def index_v3():
    """New version with smart language detection - bypasses cache"""
    return render_template('index_v3.html')

@app.route('/test')
def test_detection():
    """Test page for language detection"""
    return render_template('test_detection.html')

@app.route('/health')
def health_check():
    """Health check endpoint for monitoring"""
    return jsonify({
        "status": "healthy",
        "timestamp": time.time(),
        "api_configured": bool(API_KEY),
        "pdfs_loaded": os.path.exists('chunks.pkl'),
        "environment": os.getenv('FLASK_ENV', 'development')
    })

@app.route('/api/set_key', methods=['POST'])
def set_key():
    """Set or update API key"""
    global API_KEY
    data = request.json
    API_KEY = data.get('api_key')
    os.environ["GOOGLE_API_KEY"] = API_KEY
    
    # Reinitialize PDFs with new API key
    success, message = rag.initialize_pdfs_from_folder(API_KEY)
    
    app.logger.info(f'API key updated, PDF initialization: {message}')
    
    return jsonify({
        "status": "success",
        "pdf_status": message
    })

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Upload additional documents (optional)"""
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file:
        filename = file.filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        app.logger.info(f'File uploaded: {filename}')
        
        success, msg = rag.process_document(filepath, API_KEY)
        if success:
            return jsonify({"status": "success", "message": "Document processed"})
        else:
            app.logger.error(f'Document processing failed: {msg}')
            return jsonify({"status": "error", "message": msg}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """Main chat endpoint"""
    if not API_KEY:
        app.logger.warning('Chat request without API key')
        return jsonify({"error": "API Key not set"}), 401

    user_text = request.form.get('text')
    audio_file = request.files.get('audio')
    language = request.form.get('language', 'English')
    
    if audio_file:
        # Save audio
        audio_path = os.path.join(app.config['UPLOAD_FOLDER'], f"input_{uuid.uuid4()}.wav")
        audio_file.save(audio_path)
        
        # Transcribe
        user_text = transcriber.transcribe_audio(audio_path)
        
        # Clean up input audio
        try:
            os.remove(audio_path)
        except:
            pass
        
        # Check if transcription failed
        if user_text is None:
            app.logger.warning('Transcription failed - quota exceeded')
            return jsonify({
                "user_text": "[Voice input]",
                "response_text": "Sorry, voice transcription is temporarily unavailable due to high demand. Please try again in a minute, or type your question instead.",
                "audio_url": None
            })
    
    if not user_text:
        return jsonify({"error": "No input provided"}), 400
    
    # Auto-detect language from text if 'auto' was selected or for voice input
    if language == 'auto' or language == 'English':
        detected = detect_language_from_text(user_text)
        if detected:
            language = detected
            app.logger.info(f'Auto-detected language: {language}')
    
    app.logger.info(f'Chat request: "{user_text[:50]}..." in {language}')
    
    # RAG Context
    context = rag.get_relevant_context(user_text, API_KEY)
    
    # Debug: Log context for price queries
    if any(word in user_text.lower() for word in ['gold', 'silver', 'platinum', 'price', 'rate', 'cost']):
        app.logger.info(f'Price query detected. Context retrieved ({len(context)} chars):')
        app.logger.info(f'Context preview: {context[:200]}...' if len(context) > 200 else f'Context: {context}')
    
    # LLM Response
    model = llm.initialize_gemini()
    response_text = llm.get_gemini_response(model, user_text, context, language)
    
    # TTS
    output_filename = f"response_{uuid.uuid4()}.mp3"
    output_path = os.path.join(app.config['STATIC_FOLDER'], 'audio', output_filename)
    tts_file = tts.text_to_speech(response_text, language, output_path)
    
    audio_url = None
    if tts_file:
        audio_url = f"/static/audio/{output_filename}"
    
    app.logger.info(f'Response generated successfully')
    
    return jsonify({
        "user_text": user_text,
        "response_text": response_text,
        "audio_url": audio_url
    })

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({"error": "Not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    app.logger.error(f'Internal error: {error}')
    return jsonify({"error": "Internal server error"}), 500

@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large errors"""
    return jsonify({"error": "File too large. Maximum size is 16MB"}), 413

if __name__ == '__main__':
    # Development server (use gunicorn/waitress for production)
    debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    port = int(os.getenv('PORT', 5000))
    
    if debug_mode:
        print("⚠️  Running in DEBUG mode - DO NOT use in production!")
        app.run(debug=True, port=port)
    else:
        print("ℹ️  For production, use: gunicorn --workers 4 --bind 0.0.0.0:5000 server:app")
        app.run(debug=False, host='0.0.0.0', port=port)
