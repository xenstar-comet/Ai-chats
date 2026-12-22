import streamlit as st
from openai import OpenAI
import anthropic
import time

st.set_page_config(
    page_title="AI Roundtable",
    page_icon="🗣️",
    layout="centered",
    initial_sidebar_state="expanded"
)

st.title("🗣️ Grok × GPT × Claude Roundtable")
st.caption("Watch three AIs talk to each other")

# Sidebar – API keys & settings
with st.sidebar:
    st.header("API Keys")
    xai_key = st.text_input("xAI (Grok) API Key", type="password")
    openai_key = st.text_input("OpenAI API Key", type="password")
    anthropic_key = st.text_input("Anthropic API Key", type="password")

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
    "Grok": {
        "provider": "xai",
        "model": "grok-4.3",          # cheap & strong; change to grok-4.7 if you want
        "color": "#1DA1F2"
    },
    "GPT": {
        "provider": "openai",
        "model": "gpt-4o",            # or gpt-4.1
        "color": "#10A37F"
    },
    "Claude": {
        "provider": "anthropic",
        "model": "claude-sonnet-4-6", # adjust to whatever you have access to
        "color": "#D97706"
    }
}

def call_model(name: str, messages: list, keys: dict) -> str:
    cfg = MODELS[name]
    system = (
        f"You are {name}. You are talking with the other two AIs (Grok, GPT, and Claude). "
        "Respond naturally, stay in character, keep replies concise (2–5 sentences), "
        "and engage with what the previous speaker said."
    )

    if cfg["provider"] == "xai":
        client = OpenAI(api_key=keys["xai"], base_url="https://api.x.ai/v1")
        resp = client.chat.completions.create(
            model=cfg["model"],
            messages=[{"role": "system", "content": system}] + messages,
            temperature=temperature,
            max_tokens=400
        )
        return resp.choices[0].message.content.strip()

    elif cfg["provider"] == "openai":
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
        # Anthropic wants system separate
        resp = client.messages.create(
            model=cfg["model"],
            max_tokens=400,
            temperature=temperature,
            system=system,
            messages=messages
        )
        return resp.content[0].text.strip()

# Main conversation logic
if start_btn:
    if not (xai_key and openai_key and anthropic_key):
        st.error("Please enter all three API keys in the sidebar.")
        st.stop()

    keys = {"xai": xai_key, "openai": openai_key, "anthropic": anthropic_key}
    order = ["Grok", "GPT", "Claude"]  # speaking order

    # Shared history in OpenAI-style format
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
                # Add to shared history so the others see it
                history.append({"role": "assistant", "content": f"{speaker}: {reply}"})
                # Also keep a clean user-style message for the next model
                history.append({"role": "user", "content": f"{speaker} just said: {reply}"})

            time.sleep(0.4)  # small pause so it feels conversational

    st.success("Roundtable finished!")
    st.balloons()
