
import os
import base64
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# ============================================================
# LOAD API KEY
# ============================================================

load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")

# ============================================================
# OPENROUTER CLIENT
# ============================================================

client = OpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1"
)

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="My Chatbot",
    page_icon="🤖",
    layout="centered"
)

# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #0b1020, #111827, #172554);
    color: white;
}

.main-title {
    text-align: center;
    font-size: 42px;
    font-weight: 800;
    margin-top: 10px;
    margin-bottom: 5px;
}

.subtitle {
    text-align: center;
    color: #b9c4d6;
    font-size: 17px;
    margin-bottom: 25px;
}

.chat-card {
    background: rgba(255,255,255,0.06);
    border-radius: 18px;
    padding: 18px;
    margin-bottom: 15px;
}

.photo-card {
    background: rgba(59,130,246,0.12);
    border: 1px solid rgba(96,165,250,0.35);
    border-radius: 18px;
    padding: 15px;
    margin-bottom: 15px;
}

.stButton > button {
    border-radius: 12px;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)

# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="main-title">🤖 My Chatbot</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">AI Assistant • Powered by OpenRouter</div>',
    unsafe_allow_html=True
)

# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "uploaded_image" not in st.session_state:
    st.session_state.uploaded_image = None

# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header("⚙️ Chat Settings")

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.uploaded_image = None
        st.rerun()

    st.divider()

    st.markdown("### 📷 Upload Photo")

    image_file = st.file_uploader(
        "Choose an image",
        type=["jpg", "jpeg", "png"],
        help="Upload a photo and ask questions about it."
    )

    if image_file is not None:

        st.session_state.uploaded_image = image_file

        st.success("✅ Photo uploaded!")

        st.image(
            image_file,
            caption="Uploaded Photo",
            use_container_width=True
        )

# ============================================================
# SHOW UPLOADED PHOTO
# ============================================================

if st.session_state.uploaded_image is not None:

    st.markdown(
        '<div class="photo-card"><b>📷 Photo is ready!</b><br>'
        'Ask something about this image below.</div>',
        unsafe_allow_html=True
    )

# ============================================================
# CHAT HISTORY
# ============================================================

for message in st.session_state.messages:

    role = message["role"]

    if role == "user":

        with st.chat_message("user", avatar="👤"):
            st.markdown(message["content"])

    else:

        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(message["content"])

# ============================================================
# CHAT INPUT
# ============================================================

prompt = st.chat_input(
    "Message your AI assistant..."
)

# ============================================================
# SEND MESSAGE
# ============================================================

if prompt:

    # --------------------------------------------------------
    # SAVE USER MESSAGE
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt
        }
    )

    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    # --------------------------------------------------------
    # AI RESPONSE
    # --------------------------------------------------------

    with st.chat_message("assistant", avatar="🤖"):

        with st.spinner("Thinking..."):

            try:

                # =================================================
                # IMAGE + TEXT
                # =================================================

                if st.session_state.uploaded_image is not None:

                    image_bytes = (
                        st.session_state.uploaded_image
                        .getvalue()
                    )

                    image_base64 = base64.b64encode(
                        image_bytes
                    ).decode("utf-8")

                    mime_type = (
                        st.session_state.uploaded_image.type
                    )

                    messages = [
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": prompt
                                },
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url":
                                        f"data:{mime_type};base64,{image_base64}"
                                    }
                                }
                            ]
                        }
                    ]

                # =================================================
                # TEXT ONLY
                # =================================================

                else:

                    messages = st.session_state.messages

                # =================================================
                # OPENROUTER REQUEST
                # =================================================

                response = client.chat.completions.create(

                    model="openai/gpt-4o-mini",

                    messages=messages

                )

                answer = response.choices[0].message.content

                st.markdown(answer)

                # ------------------------------------------------
                # SAVE AI RESPONSE
                # ------------------------------------------------

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer
                    }
                )

            except Exception as e:

                answer = f"❌ Error: {str(e)}"

                st.error(answer)

# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.markdown(
    "<center>Made with ❤️ using Streamlit + OpenRouter</center>",
    unsafe_allow_html=True
) 
