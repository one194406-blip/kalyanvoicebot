from dotenv import load_dotenv
import os

load_dotenv()
key = os.getenv('GOOGLE_API_KEY')

if not key:
    print("ERROR: No API key found in .env file!")
elif key == "your_api_key_here":
    print("ERROR: API key is still the placeholder 'your_api_key_here'")
    print("\nYou need to:")
    print("1. Open the .env file")
    print("2. Replace 'your_api_key_here' with your actual Gemini API key")
    print("3. Save the file")
    print("4. Restart the server")
else:
    print(f"API key found!")
    print(f"Length: {len(key)} characters")
    print(f"First 10 chars: {key[:10]}")
    print(f"Last 5 chars: ...{key[-5:]}")
    
    if len(key) < 30:
        print("\nWARNING: API key seems too short. Gemini keys are usually 39 characters.")
    else:
        print("\nAPI key looks valid!")
