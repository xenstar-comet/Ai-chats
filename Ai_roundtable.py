import streamlit as st
from openai import OpenAI
import anthropic
import google.generativeai as genai
import time

st.set_page_config(
    page_title="AI Roundtable",
    page_icon="🗣️",
    layout="centered",
    initial_sidebar_state="expanded"
)

st.title("🗣️ GPT × Claude × Gemini Roundtable")
st.caption("Watch three AIs talk to each other")

# Sidebar – API keys & settings
with st.sidebar:
    st.header("API Keys")
    openai_key = st.text_input("OpenAI API Key", type="password")
    anthropic_key = st.text_input("Anthropic API Key", type="password")
    gemini_key = st.text_input("Google Gemini API Key", type="password")

    st.divider()
    st.header("Settings")
    topic = st.text_area(
        "Starting topic / prompt",
        value="What is the most important problem humanity should solve in the next 10 years, and why?",
        height=100
    )
    max_turns = st.slider("Number of turns (each model speaks once per turn)", 1, 8, 3)
    temperature = st.slider("Temperature", 0.0, 1.2, 0.7, 0.1)

    start_btn = st.button("Start Conversation", type="primary", use_container_width=True)

# Model configs
MODELS = {
    "GPT": {
        "provider": "openai",
        "model": "gpt-4o",
        "color": "#10A37F"
    },
    "Claude": {
        "provider": "anthropic",
        "model": "claude-sonnet-4-6",
        "color": "#D97706"
    },
    "Gemini": {
        "provider": "gemini",
        "model": "gemini-2.0-flash",
        "color": "#4285F4"
    }
}

def call_model(name: str, messages: list, keys: dict) -> str:
    cfg = MODELS[name]
    system = (
        f"You are {name}. You are talking with the other two AIs (GPT, Claude, and Gemini). "
        "Respond naturally, stay in character, keep replies concise (2–5 sentences), "
        "and engage with what the previous speaker said."
    )

    if cfg["provider"] == "openai":
        client = OpenAI(api_key=keys["openai"])
        resp = client.chat.completions.create(
            model=cfg["model"],
            messages=[{"role": "system", "content": system}] + messages,
            temperature=temperature,
            max_tokens=400
        )
        return resp.choices[0].message.content.strip()

    elif cfg["provider"] == "anthropic":
        client = anthropic.Anthropic(api_key=keys["anthropic"])
        resp = client.messages.create(
            model=cfg["model"],
            max_tokens=400,
            temperature=temperature,
            system=system,
            messages=messages
        )
        return resp.content[0].text.strip()

    elif cfg["provider"] == "gemini":
        genai.configure(api_key=keys["gemini"])
        model = genai.GenerativeModel(
            model_name=cfg["model"],
            system_instruction=system
        )
        # Convert history to Gemini format
        gemini_history = []
        for msg in messages:
            role = "user" if msg["role"] == "user" else "model"
            gemini_history.append({"role": role, "parts": [msg["content"]]})
        
        chat = model.start_chat(history=gemini_history[:-1] if gemini_history else [])
        response = chat.send_message(gemini_history[-1]["parts"][0] if gemini_history else topic)
        return response.text.strip()

# Main conversation logic
if start_btn:
    if not (openai_key and anthropic_key and gemini_key):
        st.error("Please enter all three API keys in the sidebar.")
        st.stop()

    keys = {
        "openai": openai_key,
        "anthropic": anthropic_key,
        "gemini": gemini_key
    }
    order = ["GPT", "Claude", "Gemini"]

    history = [{"role": "user", "content": topic}]

    st.markdown("### Conversation")
    st.info(f"**Topic:** {topic}")

    for turn in range(max_turns):
        for speaker in order:
            with st.chat_message(speaker, avatar="🤖"):
                with st.spinner(f"{speaker} is thinking..."):
                    try:
                        reply = call_model(speaker, history, keys)
                    except Exception as e:
                        st.error(f"{speaker} error: {e}")
                        st.stop()

                st.markdown(reply)
                history.append({"role": "assistant", "content": f"{speaker}: {reply}"})
                history.append({"role": "user", "content": f"{speaker} just said: {reply}"})

            time.sleep(0.3)

    st.success("Roundtable finished!")
    st.balloons()
