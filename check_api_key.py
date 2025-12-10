import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get the API key
api_key = os.getenv("GOOGLE_API_KEY")

print("="*60)
print("Environment Variable Check")
print("="*60)
print(f"API Key loaded: {api_key[:10] if api_key else 'None'}...{api_key[-5:] if api_key and len(api_key) > 15 else ''}")
print(f"API Key length: {len(api_key) if api_key else 0}")
print(f"Has spaces: {' ' in api_key if api_key else 'N/A'}")
has_quotes = ('"' in api_key or "'" in api_key) if api_key else 'N/A'
print(f"Has quotes: {has_quotes}")
print("="*60)

if not api_key or api_key == "your_api_key_here":
    print("\n⚠️  WARNING: API key is not set or is still the placeholder!")
    print("Please edit the .env file and replace 'your_api_key_here' with your actual Gemini API key")
    print("\nGet your API key from: https://makersuite.google.com/app/apikey")
elif len(api_key) < 30:
    print("\n⚠️  WARNING: API key seems too short. Gemini API keys are usually 39 characters long.")
else:
    print("\n✓ API key appears to be set correctly")
    print("\nTesting API key with Gemini...")
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content("Say 'API key works!'")
        print(f"✓ SUCCESS! Response: {response.text}")
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        print("\nPlease verify your API key is correct and has the necessary permissions.")
