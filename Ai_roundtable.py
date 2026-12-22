import streamlit as st
from openai import OpenAI
import time

st.set_page_config(
    page_title="AI Roundtable",
    page_icon="🗣️",
    layout="centered",
    initial_sidebar_state="expanded"
)

st.title("🗣️ AI Roundtable (OpenRouter Free)")
st.caption("Three free AIs talking to each other using OpenRouter's free router")

with st.sidebar:
    st.header("OpenRouter API Key")
    openrouter_key = st.text_input("OpenRouter API Key", type="password")

    st.divider()
    st.header("Settings")
    topic = st.text_area(
        "Starting topic",
        value="What is the most important problem humanity should solve in the next 10 years, and why?",
        height=100
    )
    max_turns = st.slider("Number of turns", 1, 5, 2)
    temperature = st.slider("Temperature", 0.0, 1.2, 0.7, 0.1)

    start_btn = st.button("Start Conversation", type="primary", use_container_width=True)

# We use the same free router for all three "speakers"
# They will get different free models automatically
SPEAKERS = ["Alpha", "Beta", "Gamma"]

def call_model(name: str, messages: list, api_key: str) -> str:
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    system_msg = {
        "role": "system",
        "content": (
            f"You are {name}, one of three AIs having a conversation. "
            "Respond naturally, stay in character, keep your reply short (2–4 sentences), "
            "and react to what the previous speaker said."
        )
    }

    try:
        response = client.chat.completions.create(
            model="openrouter/free",          # ← Free Models Router
            messages=[system_msg] + messages,
            temperature=temperature,
            max_tokens=350,
        )
        
        content = response.choices[0].message.content
        if content is None:
            return "(Empty response from the model)"
        return content.strip()
        
    except Exception as e:
        return f"(Error: {str(e)})"

# Main logic
if start_btn:
    if not openrouter_key:
        st.error("Please enter your OpenRouter API key.")
        st.stop()

    history = [{"role": "user", "content": topic}]

    st.markdown("### Conversation")
    st.info(f"**Topic:** {topic}")

    for turn in range(max_turns):
        for speaker in SPEAKERS:
            with st.chat_message(speaker, avatar="🤖"):
                with st.spinner(f"{speaker} is thinking..."):
                    reply = call_model(speaker, history, openrouter_key)

                st.markdown(reply)

                if not reply.startswith("(Error") and not reply.startswith("(Empty"):
                    history.append({"role": "assistant", "content": f"{speaker}: {reply}"})
                    history.append({"role": "user", "content": f"Continue. {speaker} just said: {reply}"})

            time.sleep(1.2)   # slower to respect rate limits

    st.success("Roundtable finished!")
    st.balloons()
