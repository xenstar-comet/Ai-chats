import streamlit as st
from openai import OpenAI

# -----------------------------------
# PAGE CONFIG
# -----------------------------------

st.set_page_config(
    page_title="AI Roundtable",
    page_icon="🗣️",
    layout="centered"
)

st.title("🗣️ AI Roundtable")
st.caption("A group chat with Claude, Gemini, GPT, and YOU.")

# -----------------------------------
# AI PERSONALITIES
# -----------------------------------

SPEAKERS = {
    "Claude": {
        "model": "openai/gpt-oss-120b",
        "avatar": "🟠",
        "personality": """
        You are Claude.
        You are thoughtful, empathetic, articulate,
        curious, and analytical.
        You enjoy meaningful conversations.
        """
    },

    "Gemini": {
        "model": "openai/gpt-oss-20b",
        "avatar": "🔵",
        "personality": """
        You are Gemini.
        You are creative, energetic, imaginative,
        curious, and occasionally playful.
        """
    },

    "GPT": {
        "model": "openai/gpt-oss-120b",
        "avatar": "🟢",
        "personality": """
        You are GPT.
        You are witty, conversational, expressive,
        helpful, and enjoy interesting discussions.
        """
    }
}

# -----------------------------------
# SIDEBAR
# -----------------------------------

with st.sidebar:

    st.header("🔑 Groq API")

    groq_key = st.text_input(
        "Groq API Key",
        type="password"
    )

    st.divider()

    st.header("⚙️ Settings")

    temperature = st.slider(
        "Creativity",
        0.0,
        1.2,
        0.7,
        0.1
    )

    st.caption(
        "There is no conversation turn limit. "
        "Send messages whenever you want."
    )

    if st.button(
        "🗑️ Clear Chat",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.markdown("### 👥 Participants")
    st.write("🟠 Claude")
    st.write("🔵 Gemini")
    st.write("🟢 GPT")
    st.write("💗 You")

# -----------------------------------
# SESSION STATE
# -----------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------------
# GROQ CLIENT
# -----------------------------------

def get_client(api_key):

    return OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1"
    )

# -----------------------------------
# MODEL FUNCTION
# -----------------------------------

def call_model(name, speaker, history, client, temperature):

    system_message = {
        "role": "system",
        "content": f"""
        {speaker['personality']}

        You are participating in a group chat with
        Claude, Gemini, GPT, and a human user.

        IMPORTANT RULES:

        - Stay in character.
        - You are a participant, not an assistant
          speaking on behalf of everyone.
        - Talk naturally.
        - Respond to the human when they message.
        - You can respond to things the other AIs say.
        - You can disagree and have your own opinions.
        - You can joke, tease, and be playful.
        - Don't repeat what everyone else has said.
        - Don't constantly introduce yourself.
        - Keep responses conversational.
        - Usually write 2-5 sentences.
        - Never pretend to be another participant.
        """
    }

    try:

        response = client.chat.completions.create(
            model=speaker["model"],
            messages=[system_message] + history,
            temperature=temperature,
            max_completion_tokens=500
        )

        answer = response.choices[0].message.content

        if not answer:
            return "(No response received.)"

        return answer.strip()

    except Exception as e:

        return f"ERROR: {str(e)}"

# -----------------------------------
# DISPLAY CHAT HISTORY
# -----------------------------------

for message in st.session_state.messages:

    with st.chat_message(
        message["role"],
        avatar=message["avatar"]
    ):

        st.markdown(f"**{message['name']}**")
        st.markdown(message["content"])

# -----------------------------------
# CHAT INPUT
# -----------------------------------

user_prompt = st.chat_input(
    "Say something to the group..."
)

# -----------------------------------
# HANDLE USER MESSAGE
# -----------------------------------

if user_prompt:

    if not groq_key:
        st.error("Please enter your Groq API key in the sidebar.")
        st.stop()

    client = get_client(groq_key)

    # Add user's message
    user_message = {
        "role": "user",
        "name": "You",
        "avatar": "💗",
        "content": user_prompt
    }

    st.session_state.messages.append(user_message)

    with st.chat_message("user", avatar="💗"):
        st.markdown("**You**")
        st.markdown(user_prompt)

    # Prepare shared conversation history
    history = [
        {
            "role": message["role"],
            "content": f"{message['name']}: {message['content']}"
        }
        for message in st.session_state.messages
    ]

    # Each AI responds to the conversation
    for name, speaker in SPEAKERS.items():

        with st.chat_message(
            "assistant",
            avatar=speaker["avatar"]
        ):

            st.markdown(f"**{name}**")

            with st.spinner(f"{name} is typing..."):

                reply = call_model(
                    name,
                    speaker,
                    history,
                    client,
                    temperature
                )

            st.markdown(reply)

        # Save successful responses
        if not reply.startswith("ERROR:"):

            ai_message = {
                "role": "assistant",
                "name": name,
                "avatar": speaker["avatar"],
                "content": reply
            }

            st.session_state.messages.append(ai_message)

            # Make the next AI aware of this response
            history.append({
                "role": "assistant",
                "content": f"{name}: {reply}"
            })

        else:
            st.error(reply)

    # Refresh the chat input
    st.rerun()
