import streamlit as st
import requests
import uuid

st.set_page_config(page_title="AI Shopping Assistant")

st.title("🛍️ AI Shopping Assistant")

message = st.text_input("Ask something")

if "conversation_id" not in st.session_state:

    st.session_state.conversation_id = str(uuid.uuid4())

if st.button("Send"):

    if message.strip():

        response = requests.post(
            "http://127.0.0.1:8000/chat",
            json={"message": message}
        )

        st.write("Status:", response.status_code)

        if response.status_code == 200:
            st.success(response.json()["response"])
        else:
            st.error(response.text)