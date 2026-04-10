import streamlit as st
from openai import OpenAI
from elevenlabs.client import ElevenLabs
import tempfile

# 🔑 API KEYS (⚠️ move to env variables in production)
OPENROUTER_API_KEY = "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"
ELEVEN_API_KEY = "e1956d0e18165bf4e213cf0c1c6e2873e666fed83f2f781888b7c71eab9e8266"


# OpenRouter client
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

# ElevenLabs client
voice = ElevenLabs(api_key=ELEVEN_API_KEY)

# UI
st.set_page_config(page_title="AI Voice Chatbot", page_icon="🤖")
st.title("🤖 AI Voice Chatbot")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Show chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Input
user_input = st.chat_input("Type your message...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.write(user_input)

    # 🔹 TEXT RESPONSE
    try:
        response = client.chat.completions.create(
            model="openai/gpt-4o-mini",
            messages=st.session_state.messages,
        )
        reply = response.choices[0].message.content

    except Exception as e:
        reply = f"⚠️ OpenRouter Error: {str(e)}"

    st.session_state.messages.append({"role": "assistant", "content": reply})

    with st.chat_message("assistant"):
        st.write(reply)

    # 🔹 VOICE RESPONSE
    try:
        audio_stream = voice.text_to_speech.convert(
            text=reply,
            voice_id="EXAVITQu4vr4xnSDxMaL",
            model_id="eleven_multilingual_v2"
        )

        # ✅ FIX: use temp file instead of static file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
            for chunk in audio_stream:
                tmp.write(chunk)
            temp_audio_path = tmp.name

        st.audio(temp_audio_path)

    except Exception as e:
        st.error("Voice error: " + str(e))