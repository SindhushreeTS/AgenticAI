from __future__ import annotations

import os

import requests
import streamlit as st
from dotenv import load_dotenv


load_dotenv()
API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="AI Shopping Assistant", page_icon="🛒", layout="wide")
st.title("AI Shopping Assistant")
st.caption("Multi-agent assistant using LangGraph + Ollama + FastAPI + SQLite")

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Session")
    user_id = st.text_input("User ID", value="guest")
    budget_input = st.text_input("Budget (optional)", value="")
    st.markdown("---")
    st.subheader("Quick Product Search")
    quick_query = st.text_input("Keyword", value="headphone")

    if st.button("Search"):
        try:
            b = float(budget_input) if budget_input.strip() else None
            resp = requests.get(
                f"{API_URL}/products/search",
                params={"query": quick_query, "budget": b, "limit": 6},
                timeout=15,
            )
            resp.raise_for_status()
            items = resp.json().get("items", [])
            if not items:
                st.info("No products found.")
            for p in items:
                st.write(
                    f"ID {p['id']} | {p['name']} | ${p['price']:.2f} | rating {p['rating']} | {p['discount_pct']}% off"
                )
        except Exception as e:
            st.error(f"Search failed: {e}")

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

prompt = st.chat_input("Ask to search, compare, recommend, add to cart, or track order")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    try:
        budget = float(budget_input) if budget_input.strip() else None
        payload = {
            "user_id": user_id,
            "message": prompt,
            "budget": budget,
        }
        r = requests.post(f"{API_URL}/chat", json=payload, timeout=30)
        r.raise_for_status()
        data = r.json()

        answer = data.get("response", "")
        st.session_state.messages.append({"role": "assistant", "content": answer})
        with st.chat_message("assistant"):
            st.markdown(answer)

            if data.get("needs_user_choice") and data.get("options"):
                ids = [str(p["id"]) for p in data["options"]]
                chosen = st.selectbox("Choose a product ID", options=ids)
                qty = st.number_input("Quantity", min_value=1, value=1)
                if st.button("Add Chosen Product to Cart"):
                    add_payload = {
                        "user_id": user_id,
                        "product_id": int(chosen),
                        "quantity": int(qty),
                    }
                    add_resp = requests.post(f"{API_URL}/cart/add", json=add_payload, timeout=15)
                    add_resp.raise_for_status()
                    msg = add_resp.json().get("message", "Added to cart")
                    st.success(msg)

    except Exception as e:
        err = f"Backend call failed: {e}"
        st.session_state.messages.append({"role": "assistant", "content": err})
        with st.chat_message("assistant"):
            st.error(err)
