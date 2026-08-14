import os
import base64
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# ============================================================
# API KEY
# ============================================================

load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["OPENROUTER_API_KEY"]
    except Exception:
        api_key = None

if api_key:
    client = OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1"
    )
else:
    client = None

MODEL = "openai/gpt-4o-mini"

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="My Chatbot",
    page_icon="🤖",
    layout="wide"
)

# ============================================================
# CSS
# ============================================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #eaf8ff,
        #d9f3ff,
        #c8edff
    );
    color: #172033;
}

.block-container {
    max-width: 1000px;
    padding-top: 25px;
    padding-bottom: 100px;
}

/* Header */

.title {
    text-align: center;
    font-size: 42px;
    font-weight: 800;
    color: #12395b;
}

.subtitle {
    text-align: center;
    font-size: 17px;
    color: #50708b;
    margin-bottom: 25px;
}

/* Chat */

[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.85);
    border: 1px solid rgba(100,160,190,0.25);
    border-radius: 18px;
    padding: 12px;
    margin-bottom: 12px;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background: #f4fbff;
}

/* Buttons */

.stButton > button {
    border-radius: 12px;
    font-weight: 600;
}

/* Upload */

[data-testid="stFileUploader"] {
    background: white;
    border-radius: 15px;
    padding: 8px;
}

/* Footer */

.footer {
    text-align: center;
    color: #527087;
    padding: 20px;
    margin-top: 30px;
}

</style>
""", unsafe_allow_html=True)

# ============================================================
# SESSION STATE
# ============================================================

if "chats" not in st.session_state:
    st.session_state.chats = {}

if "current_chat" not in st.session_state:
    st.session_state.current_chat = None

# ============================================================
# NEW CHAT FUNCTION
# ============================================================

def create_new_chat():

    chat_number = len(st.session_state.chats) + 1

    chat_id = f"Chat {chat_number}"

    st.session_state.chats[chat_id] = []

    st.session_state.current_chat = chat_id


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("## 🤖 My Chatbot")

    st.markdown("---")

    if st.button(
        "➕ New Chat",
        use_container_width=True
    ):

        create_new_chat()

        st.rerun()

    st.markdown("### 🕘 Chat History")

    if st.session_state.chats:

        for chat_id in list(
            st.session_state.chats.keys()
        ):

            messages = st.session_state.chats[chat_id]

            if messages:

                first_question = messages[0].get(
                    "content",
                    "New Chat"
                )

                title = first_question[:35]

                if st.button(
                    f"💬 {title}",
                    key=f"history_{chat_id}",
                    use_container_width=True
                ):

                    st.session_state.current_chat = chat_id

                    st.rerun()

            else:

                if st.button(
                    f"💬 {chat_id}",
                    key=f"empty_{chat_id}",
                    use_container_width=True
                ):

                    st.session_state.current_chat = chat_id

                    st.rerun()

    else:

        st.caption("No chats yet.")

    st.markdown("---")

    if st.session_state.current_chat:

        if st.button(
            "🗑️ Delete Current Chat",
            use_container_width=True
        ):

            del st.session_state.chats[
                st.session_state.current_chat
            ]

            st.session_state.current_chat = None

            st.rerun()

# ============================================================
# MAIN HEADER
# ============================================================

st.markdown(
    '<div class="title">🤖 My Chatbot</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'AI Assistant • Voice • Images • Chat'
    '</div>',
    unsafe_allow_html=True
)

# ============================================================
# NO CHAT SELECTED
# ============================================================

if st.session_state.current_chat is None:

    st.markdown(
        """
        <div style="
        text-align:center;
        margin-top:100px;
        color:#45657a;
        ">
        <h2>👋 Hello!</h2>
        <p>Start a new chat and ask me anything.</p>
        <p>🎤 Voice &nbsp; 📷 Images &nbsp; 💬 Chat</p>
        </div>
        """,
        unsafe_allow_html=True
    )

else:

    current_messages = st.session_state.chats[
        st.session_state.current_chat
    ]

    # ========================================================
    # SHOW CURRENT CHAT HISTORY
    # ========================================================

    for message in current_messages:

        with st.chat_message(
            message["role"],
            avatar=(
                "👤"
                if message["role"] == "user"
                else "🤖"
            )
        ):

            if message.get("image"):

                st.image(
                    message["image"],
                    caption="Uploaded Photo",
                    use_container_width=True
                )

            st.markdown(
                message["content"]
            )

    # ========================================================
    # PHOTO UPLOAD
    # ========================================================

    st.markdown("### 📷 Photo")

    uploaded_file = st.file_uploader(
        "Upload a photo",
        type=[
            "jpg",
            "jpeg",
            "png",
            "webp"
        ],
        label_visibility="collapsed"
    )

    if uploaded_file:

        st.image(
            uploaded_file,
            caption="Selected Photo",
            use_container_width=True
        )

    # ========================================================
    # MIC / AUDIO
    # ========================================================

    st.markdown("### 🎤 Voice Question")

    audio_file = st.audio_input(
        "Tap the microphone and speak"
    )

    voice_question = None

    if audio_file:

        st.audio(audio_file)

        if client:

            with st.spinner(
                "🎤 Converting your voice to text..."
            ):

                try:

                    transcription = client.audio.transcriptions.create(
                        model="openai/whisper-1",
                        file=(
                            "voice_question.wav",
                            audio_file.getvalue(),
                            "audio/wav"
                        )
                    )

                    voice_question = transcription.text

                    st.success(
                        "✅ Your question:"
                    )

                    st.info(
                        voice_question
                    )

                except Exception as e:

                    st.error(
                        f"Voice conversion error: {e}"
                    )

    # ========================================================
    # TEXT INPUT
    # ========================================================

    typed_question = st.chat_input(
        "Message your AI assistant..."
    )

    # ========================================================
    # FINAL QUESTION
    # ========================================================

    question = (
        typed_question
        if typed_question
        else voice_question
    )

    # ========================================================
    # SEND QUESTION
    # ========================================================

    if question:

        if not client:

            st.error(
                "❌ OPENROUTER_API_KEY not found."
            )

            st.stop()

        # ----------------------------------------------------
        # IMAGE DATA
        # ----------------------------------------------------

        image_bytes = None

        if uploaded_file:

            image_bytes = uploaded_file.getvalue()

        # ----------------------------------------------------
        # SHOW USER QUESTION
        # ----------------------------------------------------

        with st.chat_message(
            "user",
            avatar="👤"
        ):

            if image_bytes:

                st.image(
                    image_bytes,
                    caption="Uploaded Photo",
                    use_container_width=True
                )

            st.markdown(question)

        # ----------------------------------------------------
        # SAVE USER MESSAGE
        # ----------------------------------------------------

        current_messages.append(
            {
                "role": "user",
                "content": question,
                "image": image_bytes
            }
        )

        # ----------------------------------------------------
        # PREPARE API HISTORY
        # ----------------------------------------------------

        api_messages = []

        for message in current_messages:

            if (
                message["role"] == "user"
                and message.get("image")
            ):

                encoded_image = base64.b64encode(
                    message["image"]
                ).decode("utf-8")

                content = [
                    {
                        "type": "text",
                        "text": message["content"]
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url":
                            "data:image/jpeg;base64,"
                            + encoded_image
                        }
                    }
                ]

                api_messages.append(
                    {
                        "role": "user",
                        "content": content
                    }
                )

            else:

                api_messages.append(
                    {
                        "role": message["role"],
                        "content": message["content"]
                    }
                )

        # ----------------------------------------------------
        # AI RESPONSE
        # ----------------------------------------------------

        with st.chat_message(
            "assistant",
            avatar="🤖"
        ):

            with st.spinner(
                "🤖 Thinking..."
            ):

                try:

                    response = client.chat.completions.create(
                        model=MODEL,
                        messages=api_messages
                    )

                    answer = (
                        response
                        .choices[0]
                        .message
                        .content
                    )

                    st.markdown(answer)

                except Exception as e:

                    answer = (
                        f"❌ Error: {str(e)}"
                    )

                    st.error(answer)

        # ----------------------------------------------------
        # SAVE AI RESPONSE
        # ----------------------------------------------------

        current_messages.append(
            {
                "role": "assistant",
                "content": answer,
                "image": None
            }
        )

        st.rerun()

# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        <b>🤖 My Chatbot</b>
        <br>
        Your AI Assistant
        <br><br>
        © 2026 My Chatbot
    </div>
    """,
    unsafe_allow_html=True
        )

    

