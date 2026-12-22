import streamlit as st
from openai import OpenAI
import time

# -----------------------------------
# PAGE CONFIG
# -----------------------------------

st.set_page_config(
    page_title="AI Roundtable",
    page_icon="🗣️",
    layout="centered",
    initial_sidebar_state="expanded"
)

st.title("🗣️ AI Roundtable")
st.caption("Claude, Gemini & GPT personas powered directly by Groq")

# -----------------------------------
# GROQ MODELS
# -----------------------------------

SPEAKERS = {
    "Claude": {
        "model": "openai/gpt-oss-120b",
        "avatar": "🟠",
        "personality": "Thoughtful, nuanced, articulate and analytical."
    },
    "Gemini": {
        "model": "openai/gpt-oss-20b",
        "avatar": "🔵",
        "personality": "Creative, curious, energetic and imaginative."
    },
    "GPT": {
        "model": "openai/gpt-oss-120b",
        "avatar": "🟢",
        "personality": "Conversational, witty, helpful and insightful."
    }
}

# -----------------------------------
# SIDEBAR
# -----------------------------------

with st.sidebar:
    st.header("🔑 Groq API Key")

    groq_key = st.text_input(
        "Enter your Groq API key",
        type="password"
    )

    st.divider()

    st.header("⚙️ Settings")

    topic = st.text_area(
        "Starting topic",
        value="What is the most important problem humanity should solve in the next 10 years, and why?",
        height=120
    )

    max_turns = st.slider(
        "Number of rounds",
        min_value=1,
        max_value=6,
        value=3
    )

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.2,
        value=0.7,
        step=0.1
    )

    start_btn = st.button(
        "🚀 Start Conversation",
        type="primary",
        use_container_width=True
    )

# -----------------------------------
# GROQ CLIENT
# -----------------------------------

def call_model(name, speaker, messages, client, temperature):

    system_msg = {
        "role": "system",
        "content": f"""
You are {name}, participating in an AI roundtable.

Your personality:
{speaker['personality']}

You are having a natural conversation with two other AI personas.

Rules:
- Stay in character.
- Respond directly to the previous speaker.
- Share your own opinions and reasoning.
- Disagree respectfully when appropriate.
- Avoid repeating previous arguments.
- Keep responses around 2-4 sentences.
- Make the conversation feel natural and engaging.
"""
    }

    try:
        response = client.chat.completions.create(
            model=speaker["model"],
            messages=[system_msg] + messages,
            temperature=temperature,
            max_completion_tokens=500
        )

        content = response.choices[0].message.content

        if not content:
            return "(Empty response)"

        return content.strip()

    except Exception as e:
        return f"(Error: {str(e)})"


# -----------------------------------
# MAIN CONVERSATION
# -----------------------------------

if start_btn:

    if not groq_key:
        st.error("Please enter your Groq API key.")
        st.stop()

    if not topic.strip():
        st.error("Please enter a conversation topic.")
        st.stop()

    client = OpenAI(
        api_key=groq_key,
        base_url="https://api.groq.com/openai/v1"
    )

    history = [
        {
            "role": "user",
            "content": topic
        }
    ]

    st.divider()

    st.subheader("💬 Roundtable Conversation")

    st.info(f"**Topic:** {topic}")

    progress = st.progress(0)

    total_responses = max_turns * len(SPEAKERS)
    response_count = 0

    for turn in range(max_turns):

        st.markdown(f"### Round {turn + 1}")

        for name, speaker in SPEAKERS.items():

            with st.chat_message(
                name.lower(),
                avatar=speaker["avatar"]
            ):

                st.markdown(f"**{name}**")

                with st.spinner(f"{name} is thinking..."):

                    reply = call_model(
                        name,
                        speaker,
                        history,
                        client,
                        temperature
                    )

                st.markdown(reply)

                if not reply.startswith("(Error") and not reply.startswith("(Empty"):
                    history.append({
                        "role": "assistant",
                        "content": f"{name}: {reply}"
                    })

                    history.append({
                        "role": "user",
                        "content": (
                            f"Continue the roundtable discussion. "
                            f"Respond naturally to {name}'s contribution. "
                            "Add something new rather than repeating points."
                        )
                    })

                else:
                    st.error(reply)

            response_count += 1
            progress.progress(response_count / total_responses)

            time.sleep(0.4)

    st.success("🎉 Roundtable finished!")

    st.balloons()

    st.divider()

    st.subheader("📜 Conversation Complete")

    st.write(f"Total rounds: {max_turns}")
    st.write(f"Total speakers: {len(SPEAKERS)}")
    st.write(f"Total responses: {total_responses}")
