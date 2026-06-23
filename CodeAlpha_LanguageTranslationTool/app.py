import streamlit as st
from deep_translator import GoogleTranslator
from deep_translator.constants import GOOGLE_LANGUAGES_TO_CODES
from langdetect import detect
from gtts import gTTS
import pyperclip
from streamlit_mic_recorder import speech_to_text

# Page Settings
st.set_page_config(page_title="AI Language Translator", page_icon="🌍")
st.markdown("""
<style>
.main {
    background-color: #0E1117;
}

.stButton>button {
    background-color: #4CAF50;
    color: white;
    border-radius: 10px;
    height: 3em;
    width: 100%;
    font-size: 16px;
}

.stTextArea textarea {
    border-radius: 10px;
}

.stSelectbox div {
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

# Title
st.title("🌍 AI-Powered Language Translator")
st.subheader("Translate Text into 100+ Languages with Voice Support 🔊")
st.write("Translate text into 100+ languages")

# Sidebar
st.sidebar.title("ℹ️ About")
st.sidebar.info(
    """
    CodeAlpha AI Internship Project

    Features:
    ✅ 100+ Languages
    ✅ Auto Language Detection
    ✅ Text to Speech
    ✅ Download Translation
    ✅ Translation History
    """
)

# Language list
languages = GOOGLE_LANGUAGES_TO_CODES
language_names = sorted(languages.keys())

# Text Input
st.subheader("🎤 Speak or Type Text")

speech_text = speech_to_text(
    language='en',
    start_prompt="🎤 Speak",
    stop_prompt="⏹ Stop",
    use_container_width=True,
    just_once=True,
    key='STT'
)
if "text" not in st.session_state:
    st.session_state.text = ""

if speech_text:
    st.session_state.text = speech_text
    st.success("🎤 Voice Input Captured!")

text = st.text_area(
    "📝 Enter Text",
    value=st.session_state.text
)

# Character Counter
st.caption(f"Characters: {len(text)}")
word_count = len(text.split())
st.caption(f"Words: {word_count}")

# Auto Detect Language
if text:
    try:
        detected_lang = detect(text)
        st.info(f"🔍 Detected Language Code: {detected_lang}")
    except Exception as e:
        st.error(f"Error detecting language: {e}")

# Language Selection
col1, col2 = st.columns(2)

# Session state initialize
if "source" not in st.session_state:
    st.session_state.source = "english"

if "target" not in st.session_state:
    st.session_state.target = "hindi"

# Swap button
if st.button("🔄 Swap Languages"):
    st.session_state.source, st.session_state.target = (
        st.session_state.target,
        st.session_state.source,
    )

col1, col2 = st.columns(2)

with col1:
    source = st.selectbox(
        "Source Language",
        language_names,
        index=language_names.index(st.session_state.source)
    )

with col2:
    target = st.selectbox(
        "Target Language",
        language_names,
        index=language_names.index(st.session_state.target)
    )

# Update session state
st.session_state.source = source
st.session_state.target = target

# History
if "history" not in st.session_state:
    st.session_state.history = []

# Translate Button
if st.button("🔄 Translate"):

    if text.strip() == "":
        st.warning("Please enter some text.")
    else:
        try:
            translated = GoogleTranslator(
                source='auto',
                target=languages[target]
            ).translate(text)

            st.success("✅ Translation Completed")

            st.text_area(
                "Translated Text",
                translated,
                height=150
            )
            if st.button("📋 Copy Translation"):
             pyperclip.copy(translated)
             st.success("Copied to clipboard!")
             # Save History
            st.session_state.history.append(
                {
                    "Original": text,
                    "Translated": translated
                }
            )

            # Text to Speech
            try:
                tts = gTTS(
                    text=translated,
                    lang=languages[target]
                )

                tts.save("output.mp3")

                audio_file = open("output.mp3", "rb")
                st.audio(audio_file.read())

            except Exception as e:
                st.warning("Audio not available for this language.")

            # Download Button
            st.download_button(
                label="📥 Download Translation",
                data=translated,
                file_name="translation.txt",
                mime="text/plain"
            )

        except Exception as e:
            st.error(f"Error: {e}")

# History Section
if st.session_state.history:
    st.subheader("📜 Translation History")

    for i, item in enumerate(reversed(st.session_state.history), 1):
        st.write(f"### Translation {i}")
        st.info(item["Original"])
        st.success(item["Translated"])

# Footer
st.markdown("---")
st.markdown("Made with ❤️ using Streamlit")
st.markdown("---")

st.markdown(
    "<center>Made with ❤️ by Karan | CodeAlpha AI Internship Project</center>",
    unsafe_allow_html=True
)