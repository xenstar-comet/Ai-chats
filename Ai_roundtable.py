import streamlit as st
from openai import OpenAI
import time

st.set_page_config(
    page_title="AI Roundtable",
    page_icon="🗣️",
    layout="centered",
    initial_sidebar_state="expanded"
)

st.title("🗣️ AI Roundtable (OpenRouter)")
st.caption("Three free AIs talking to each other")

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
    max_turns = st.slider("Number of turns", 1, 6, 3)
    temperature = st.slider("Temperature", 0.0, 1.2, 0.7, 0.1)

    start_btn = st.button("Start Conversation", type="primary", use_container_width=True)

# Currently free models
MODELS = {
    "Nemotron": {
        "model": "nvidia/nemotron-3.5-lightning:free",
    },
    "GLM": {
        "model": "z-ai/glm-5.3:free",
    },
    "Gemma": {
        "model": "google/gemma-4-31b-it:free",
    }
}

def call_model(name: str, messages: list, api_key: str) -> str:
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    system_msg = {
        "role": "system",
        "content": (
            f"You are {name}. You are talking with two other AIs. "
            "Respond naturally, stay in character, keep replies short (2–4 sentences), "
            "and react to what the previous speaker said."
        )
    }

    try:
        response = client.chat.completions.create(
            model=MODELS[name]["model"],
            messages=[system_msg] + messages,
            temperature=temperature,
            max_tokens=400,
        )
        
        # Safely get the content
        content = response.choices[0].message.content
        if content is None:
            return "(The model returned an empty response. Trying again or skip.)"
        return content.strip()
        
    except Exception as e:
        return f"(Error from {name}: {str(e)})"

# Main logic
if start_btn:
    if not openrouter_key:
        st.error("Please enter your OpenRouter API key.")
        st.stop()

    order = ["Nemotron", "GLM", "Gemma"]
    history = [{"role": "user", "content": topic}]

    st.markdown("### Conversation")
    st.info(f"**Topic:** {topic}")

    for turn in range(max_turns):
        for speaker in order:
            with st.chat_message(speaker, avatar="🤖"):
                with st.spinner(f"{speaker} is thinking..."):
                    reply = call_model(speaker, history, openrouter_key)

                st.markdown(reply)
                
                # Only add to history if it's a real reply
                if not reply.startswith("(Error") and not reply.startswith("(The model"):
                    history.append({"role": "assistant", "content": f"{speaker}: {reply}"})
                    history.append({"role": "user", "content": f"Continue the conversation. {speaker} just said: {reply}"})

            time.sleep(0.8)

    st.success("Roundtable finished!")
    st.balloons()
