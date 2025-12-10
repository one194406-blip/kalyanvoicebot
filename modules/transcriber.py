import google.generativeai as genai
import os
import time

# Use the same robust model list as LLM
MODELS = [
    'gemini-1.5-flash',      # Priority 1: Default
    'gemini-1.5-flash-8b',   # Priority 2: Faster fallback
    'gemini-2.5-flash',      # Priority 3: Latest
    'gemini-2.0-flash',      # Priority 4: Newer
    'gemini-1.5-pro',        # Priority 5: High quality
]

def transcribe_audio(audio_path):
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return "Error: Google API Key not found."
    
    genai.configure(api_key=api_key)
    
    print(f"🎤 Transcribing file: {audio_path}")
    
    # Iterate through models for fallback
    for model_name in MODELS:
        print(f"🔄 Transcription attempt with: {model_name}")
        try:
            # Upload the audio file to Gemini
            # Note: We upload inside the loop because if a model fails, we might need to re-upload 
            # or simply use the same file object if it persists, but simpler to just re-upload for robustness
            audio_file = genai.upload_file(path=audio_path)
            
            # Wait for processing
            while audio_file.state.name == "PROCESSING":
                time.sleep(1)
                audio_file = genai.get_file(audio_file.name)
            
            if audio_file.state.name == "FAILED":
               print(f"❌ Audio processing failed on upload for {model_name}")
               continue

            # Initialize the model
            model = genai.GenerativeModel(model_name)
            
            # Generate transcription
            response = model.generate_content(["Transcribe the following audio file into text. Return ONLY the text.", audio_file])
            
            # Cleanup
            audio_file.delete()
            
            if response.text:
                print(f"✅ Transcription success with {model_name}")
                return response.text
                
        except Exception as e:
            error_str = str(e)
            print(f"❌ Transcription failed with {model_name}: {error_str}")
            
            # Check for quota/rate limits
            if '429' in error_str or 'quota' in error_str.lower() or 'rate' in error_str.lower():
                time.sleep(1) # Short pause before next model
                continue
            else:
                # Non-quota error, still try next model just in case
                continue
    
    print("❌ All transcription models failed.")
    return None
