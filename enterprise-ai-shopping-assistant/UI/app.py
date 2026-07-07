import uuid
import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000/chat"

st.set_page_config(
    page_title="Enterprise AI Shopping Assistant",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 Enterprise AI Shopping Assistant")

st.caption(
    "CrewAI + LangGraph + Ollama + FastAPI"
)

# -----------------------
# Session
# -----------------------

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------
# Display History
# -----------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

# -----------------------
# User Input
# -----------------------

prompt = st.chat_input(
    "Search products..."
)

if prompt:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt
        }
    )

    with st.chat_message("user"):

        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner("Searching..."):

            response = requests.post(

                API_URL,

                json={
                    "session_id": st.session_state.session_id,
                    "message": prompt
                }

            )

            answer = response.json()["response"]

            st.markdown(answer)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer
        }
    )