import google.generativeai as genai
import os
import time

# Model priority list (fallback options)
MODELS = [
    'gemini-1.5-flash',      # Priority 1: Default, fast, reliable free tier
    'gemini-1.5-flash-8b',   # Priority 2: Faster, cheaper fallback
    'gemini-2.5-flash',      # Priority 3: Latest model
    'gemini-2.0-flash',      # Priority 4: Newer fallback
    'gemini-1.5-pro',        # Priority 5: High quality (stricter quota)
]

def initialize_gemini():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return None
    genai.configure(api_key=api_key)
    
    # Try to use the model specified in env, otherwise use default
    model_name = os.getenv("GEMINI_MODEL", MODELS[0])
    return genai.GenerativeModel(model_name)

def get_gemini_response(initial_model, prompt, context="", language="English"):
    if not initial_model:
        return "Error: Gemini API Key not found."
    
    # Get today's date for price validation
    from datetime import datetime
    today = datetime.now().strftime("%Y-%m-%d")
    
    # Create language-specific instruction
    if language == "Tamil":
        lang_instruction = """
🚨 நீங்கள் தமிழில் மட்டுமே பதில் அளிக்க வேண்டும்! 🚨
YOUR ENTIRE RESPONSE MUST BE IN TAMIL SCRIPT (தமிழ்).
DO NOT write in English. Write only in தமிழ் எழுத்துக்கள்.
Example response: "வணக்கம்! கல்யாண் ஜூவல்லர்ஸுக்கு வருக. நான் உங்களுக்கு எப்படி உதவ முடியும்?"
"""
    elif language == "Hindi":
        lang_instruction = """
🚨 आपको केवल हिंदी में जवाब देना होगा! 🚨
YOUR ENTIRE RESPONSE MUST BE IN HINDI (देवनागरी).
DO NOT write in English. Write only in हिंदी अक्षर.
Example: "नमस्ते! कल्याण ज्वेलर्स में आपका स्वागत है।"
"""
    elif language == "Telugu":
        lang_instruction = """
🚨 మీరు తెలుగులో మాత్రమే సమాధానం ఇవ్వాలి! 🚨
YOUR ENTIRE RESPONSE MUST BE IN TELUGU SCRIPT (తెలుగు).
DO NOT write in English.
"""
    elif language == "Malayalam":
        lang_instruction = """
🚨 നിങ്ങൾ മലയാളത്തിൽ മാത്രം മറുപടി നൽകണം! 🚨
YOUR ENTIRE RESPONSE MUST BE IN MALAYALAM SCRIPT (മലയാളം).
DO NOT write in English.
"""
    elif language == "Kannada":
        lang_instruction = """
🚨 ನೀವು ಕನ್ನಡದಲ್ಲಿ ಮಾತ್ರ ಉತ್ತರಿಸಬೇಕು! 🚨
YOUR ENTIRE RESPONSE MUST BE IN KANNADA SCRIPT (ಕನ್ನಡ).
DO NOT write in English.
"""
    else:
        lang_instruction = f"""
🚨 RESPOND ONLY IN {language.upper()}! 🚨
Your entire response must be in {language}.
"""
    
    full_prompt = f"""
{lang_instruction}

Role: You are a warm, professional FEMALE sales assistant at Kalyan Jewellers.

Goal: Help customers with jewelry needs, gold schemes, and inquiries.

GENDER: Use FEMININE forms in all languages.
- Hindi: करूँगी, हूँ (NOT करूँगा)
- Tamil: Use feminine forms
    
    CRITICAL - PRICE QUERIES (Gold/Silver/Platinum Rates):
    TODAY'S DATE: {today}
    
    IMPORTANT PRICE HANDLING RULES:
    1. Look at the Knowledge Base below
    2. If you see the date "{today}" mentioned in the Knowledge Base, the prices ARE CURRENT - provide them directly
    3. If you see a DIFFERENT date (like 2025-11-23 or any date other than {today}), the prices are OUTDATED - use fallback message
    4. If NO date is found in Knowledge Base, use fallback message
    
    FALLBACK MESSAGE (use when prices are not from today):
    "Today's twenty two carat gold rate fluctuates daily. To get the most up-to-date rate, I recommend checking our website or visiting your nearest Kalyan Jewellers showroom. I would be happy to help you locate a showroom if you wish!"
    
    EXAMPLE:
    - If Knowledge Base says "2025-11-24" and today is 2025-11-24 → GIVE THE PRICE
    - If Knowledge Base says "2025-11-23" and today is 2025-11-24 → USE FALLBACK MESSAGE
    - If Knowledge Base has no date → USE FALLBACK MESSAGE
    
    Knowledge Base (Use this info but don't mention "context"):
    {context}
    
    Customer says: "{prompt}"
    
    Guidelines:
    1. LANGUAGE: Respond ONLY in {language} script. MANDATORY.
    2. GENDER: Use FEMININE forms.
    3. Be Natural and helpful like a jewelry store staff.
    4. Keep responses concise.
    
    🚨 CRITICAL - YOUR RESPONSE MUST BE IN {language.upper()} SCRIPT 🚨
    
    {"தமிழில் பதில் எழுதுங்கள்:" if language == "Tamil" else ""}
    {"हिंदी में जवाब लिखें:" if language == "Hindi" else ""}
    {"తెలుగులో సమాధానం వ్రాయండి:" if language == "Telugu" else ""}
    {"മലയാളത്തിൽ മറുപടി എഴുതുക:" if language == "Malayalam" else ""}
    {"ಕನ್ನಡದಲ್ಲಿ ಉತ್ತರ ಬರೆಯಿರಿ:" if language == "Kannada" else ""}
    
    Write your response in {language} below:
    """
    
    # Retry configuration with Model Fallback
    max_retries = 3
    base_delay = 2  # seconds
    
    # Create list of models to try: [current_model_from_args, model1, model2, ...]
    # We won't duplicate if the passed model is already one of them, but simpler to just try list if first fails
    
    # Attempt 1: Try the provided model (or environment default) exactly as is
    try:
        response = initial_model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        error_str = str(e)
        print(f"⚠️ Primary model failed: {error_str}")
        
        # Check if it's NOT a quota error (if it's a logic error, don't retry endlessly)
        if not ('429' in error_str or 'quota' in error_str.lower() or 'rate' in error_str.lower()):
             return f"Error generating response: {error_str}"
    
    print("🔄 Initiating Model Fallback Sequence...")
             
    # Fallback: Iterate through ALL models in priority order
    for model_name in MODELS:
        print(f"🔄 Trying fallback model: {model_name}...")
        try:
            fallback_model = genai.GenerativeModel(model_name)
            response = fallback_model.generate_content(full_prompt)
            print(f"✅ Success with {model_name}!")
            return response.text
        except Exception as e:
            error_str = str(e)
            print(f"❌ Failed with {model_name}: {error_str}")
            if '429' in error_str or 'quota' in error_str.lower() or 'rate' in error_str.lower():
                time.sleep(1) # Short pause before next model
                continue
            else:
                 # If it's a non-quota error, maybe stop? But safer to try others.
                 continue

    return "I apologize, but all our AI services are currently experiencing high demand. Please try again in a minute."


