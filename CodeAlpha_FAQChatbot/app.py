
import streamlit as st
import pandas as pd
import re
import time
from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# - PAGE SETTINGS 
st.set_page_config(page_title="FAQ Chatbot", page_icon="🤖")

# - LOAD DATA 
data = pd.read_csv("faq_data.csv")

questions = data["Question"].reset_index(drop=True)
answers = data["Answer"].reset_index(drop=True)

# TEXT CLEANING 
def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    return text

cleaned_questions = [clean_text(q) for q in questions]

#  TF-IDF 
vectorizer = TfidfVectorizer()
question_vectors = vectorizer.fit_transform(cleaned_questions)

#  SESSION STATE
if "messages" not in st.session_state:
    st.session_state.messages = []

#  SIDEBAR -
st.sidebar.title("🤖 FAQ Chatbot")

st.sidebar.write(f"Total FAQs : {len(data)}")
st.sidebar.write(f"Messages : {len(st.session_state.messages)}")

# Search FAQ
search = st.sidebar.text_input("🔍 Search FAQ")

if search:
    result = data[data["Question"].str.contains(search, case=False)]
    st.sidebar.dataframe(result)

# Download Chat
chat_history = ""

for msg in st.session_state.messages:
    chat_history += f"{msg['role']} : {msg['content']}\n\n"

st.sidebar.download_button(
    "📥 Download Chat",
    chat_history,
    file_name="chat_history.txt"
)

# Clear Chat
if st.sidebar.button("🗑 Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# TITLE
st.title("🤖 FAQ Chatbot")

#  USER INPUT 
user_input = st.chat_input("Ask your question")

if user_input:

    current_time = datetime.now().strftime("%H:%M")

    # Save User Message
    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input,
            "time": current_time
        }
    )

    # Process Input
    cleaned_input = clean_text(user_input)
    user_vector = vectorizer.transform([cleaned_input])

    similarity = cosine_similarity(user_vector, question_vectors)

    # Top 3 Similar Questions
    top_indices = similarity.argsort()[0][-3:][::-1]

    similar_questions = []

    for i in top_indices:
        similar_questions.append(questions.iloc[i])

    # Best Match
    score = similarity.max()
    index = similarity.argmax()

    confidence = round(score * 100, 2)

    # Response
    if score < 0.3:
        response = "❌ Sorry, I don't understand your question."
    else:
        with st.spinner("🤖 Bot is typing..."):
            time.sleep(1)

        response = answers.iloc[index]

    # Confidence Score
    response += f"\n\nConfidence Score : {confidence}%"

    # Related Questions
    response += "\n\nRelated Questions:\n"

    for q in similar_questions:
        response += f"🔹 {q}\n"

    # Save Bot Response
    current_time = datetime.now().strftime("%H:%M")

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": response,
            "time": current_time
        }
    )

# DISPLAY CHAT 
for msg in st.session_state.messages:

    with st.chat_message(msg["role"]):

        st.write(msg["content"])

        if "time" in msg:
            st.caption(msg["time"])

# CONFIDENCE BAR 
if user_input:
    st.progress(int(confidence))
    st.caption(f"Confidence : {confidence}%")

#  FEEDBACK 
feedback = st.radio(
    "Was this answer helpful?",
    ["👍 Yes", "👎 No"]
)

if feedback == "👍 Yes":
    st.success("Thanks for your feedback!")
