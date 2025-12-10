# API Versions Used in Voice Bot

## Google Gemini API Versions

### 1. **Gemini Model for Transcription**
- **Model**: `gemini-2.0-flash-001`
- **Location**: `modules/transcriber.py`
- **Purpose**: Audio transcription (speech-to-text)
- **Why this version**: Latest stable version, free tier compatible, optimized for fast responses

### 2. **Gemini Model for Chat/LLM**
- **Model**: `gemini-2.0-flash-exp` (default in llm.py)
- **Location**: `modules/llm.py`
- **Purpose**: Text generation and conversation
- **Alternative**: Can use `gemini-pro` or `gemini-1.5-flash`

### 3. **Gemini Embedding Model**
- **Model**: `models/embedding-001`
- **Location**: `modules/rag.py`
- **Purpose**: Creating text embeddings for RAG (vector search)
- **Task Types Used**:
  - `retrieval_document` - for document chunks
  - `retrieval_query` - for search queries

## Python Package Versions

The system uses the **latest versions** of:
- `google-generativeai` - Google's official Gemini Python SDK
- `langchain-google-genai` - LangChain integration for Gemini
- `langchain-core` - Core LangChain functionality

## API Key Requirements

Your Gemini API key needs to have access to:
1. ✅ Gemini Pro/Flash models (text generation)
2. ✅ Gemini 2.0 Flash (transcription)
3. ✅ Embedding API (for RAG)
4. ✅ File API (for audio upload)

## How to Get Your API Key

1. Go to: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key (it should be ~39 characters long)
4. Paste it in your `.env` file

## Current Issue

**Your `.env` file still has the placeholder value!**

The check script shows:
```
API Key loaded: your_api_k..._here
API Key length: 17
```

A real Gemini API key should be about 39 characters long and look like:
```
AIzaSyD-xxxxxxxxxxxxxxxxxxxxxxxxxxx
```

## Fix Instructions

1. Open the `.env` file in your editor
2. Find the line: `GOOGLE_API_KEY=your_api_key_here`
3. Replace `your_api_key_here` with your actual API key
4. Save the file
5. Restart the server

Example:
```env
# Before
GOOGLE_API_KEY=your_api_key_here

# After (with your real key)
GOOGLE_API_KEY=AIzaSyD-xxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Important**: 
- Don't add quotes around the key
- Don't add spaces
- Make sure there's no extra characters

After updating, restart the server and it should work!
