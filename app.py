import streamlit as st
import os
import tempfile
from dotenv import load_dotenv
from modules import llm, transcriber, tts, rag
from audiorecorder import audiorecorder

# Load environment variables
load_dotenv()

# Page Config
st.set_page_config(page_title="Multi-Lingual Voice Bot", layout="wide")

st.title("🤖 Multi-Lingual Voice RAG Bot")

# Sidebar for Settings
with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("Gemini API Key", type="password")
    if api_key:
        os.environ["GOOGLE_API_KEY"] = api_key
    
    st.divider()
    st.header("RAG Data")
    uploaded_file = st.file_uploader("Upload a PDF or Text file", type=["pdf", "txt"])
    if uploaded_file and api_key:
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_path = tmp_file.name
        
        with st.spinner("Processing document..."):
            vectorstore, msg = rag.process_document(tmp_path, api_key)
            if vectorstore:
                st.success("Document processed!")
            else:
                st.error(f"Error: {msg}")
    
    st.divider()
    language = st.selectbox("Language", ["English", "Spanish", "French", "Hindi", "Tamil", "Telugu", "Malayalam", "Kannada", "Japanese"])

# Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "audio" in message:
            st.audio(message["audio"])

# Voice Input Section
st.write("🎙️ **Voice Input**")
audio = audiorecorder("Click to record", "Recording...")

if len(audio) > 0:
    # Save audio to temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_audio:
        audio.export(tmp_audio.name, format="wav")
        audio_path = tmp_audio.name
    
    # Transcribe
    with st.spinner("Transcribing..."):
        text = transcriber.transcribe_audio(audio_path)
    
    if text:
        # Add user message
        st.session_state.messages.append({"role": "user", "content": text})
        with st.chat_message("user"):
            st.markdown(text)
        
        # Process Response
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            message_placeholder.markdown("Thinking...")
            
            # Get Context from RAG
            context = ""
            if uploaded_file:
                context = rag.get_relevant_context(text, os.getenv("GOOGLE_API_KEY"))
            
            # Get LLM Response
            model = llm.initialize_gemini()
            response_text = llm.get_gemini_response(model, text, context)
            
            message_placeholder.markdown(response_text)
            
            # TTS
            audio_file = tts.text_to_speech(response_text, language)
            if audio_file:
                st.audio(audio_file)
                st.session_state.messages.append({"role": "assistant", "content": response_text, "audio": audio_file})
            else:
                st.session_state.messages.append({"role": "assistant", "content": response_text})

# Text Input (Fallback)
if user_input := st.chat_input("Type your message..."):
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)
    
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        message_placeholder.markdown("Thinking...")
        
        context = ""
        if uploaded_file:
            context = rag.get_relevant_context(user_input, os.getenv("GOOGLE_API_KEY"))
        
        model = llm.initialize_gemini()
        response_text = llm.get_gemini_response(model, user_input, context)
        
        message_placeholder.markdown(response_text)
        
        audio_file = tts.text_to_speech(response_text, language)
        if audio_file:
            st.audio(audio_file)
            st.session_state.messages.append({"role": "assistant", "content": response_text, "audio": audio_file})
        else:
            st.session_state.messages.append({"role": "assistant", "content": response_text})
