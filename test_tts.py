from modules import tts
import os

# Test TTS for all languages
test_cases = [
    ("English", "Hello, welcome to Kalyan Jewellers"),
    ("Tamil", "வணக்கம், கல்யாண் ஜூவல்லர்ஸ்க்கு வரவேற்கிறோம்"),
    ("Hindi", "नमस्ते, कल्याण ज्वैलर्स में आपका स्वागत है"),
    ("Malayalam", "നമസ്കാരം, കല്യാൺ ജ്വല്ലേഴ്സിലേക്ക് സ്വാഗതം"),
    ("Kannada", "ನಮಸ್ಕಾರ, ಕಲ್ಯಾಣ್ ಜ್ವೆಲ್ಲರ್ಸ್‌ಗೆ ಸುಸ್ವಾಗತ")
]

print("Testing TTS for all languages...\n")

for language, text in test_cases:
    print(f"Testing {language}...")
    output_file = f"test_{language.lower()}.mp3"
    result = tts.text_to_speech(text, language, output_file)
    
    if result and os.path.exists(result):
        file_size = os.path.getsize(result)
        print(f"[OK] {language} TTS SUCCESS - File: {result} ({file_size} bytes)\n")
    else:
        print(f"[FAIL] {language} TTS FAILED\n")

print("Test complete!")
