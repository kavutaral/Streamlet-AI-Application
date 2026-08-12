import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# ==========================
# Load API Key
# ==========================
load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

# ==========================
# Page Config
# ==========================
st.set_page_config(
    page_title="My Chatbot",
    page_icon="🤖",
    layout="centered"
)

# ==========================
# Custom CSS
# ==========================
st.markdown("""
<style>

.stApp{
background: linear-gradient(135deg,#0f172a,#1e293b,#111827);
color:white;
}

.main-title{
text-align:center;
font-size:45px;
font-weight:bold;
color:#38bdf8;
}

.sub-title{
text-align:center;
font-size:18px;
color:#cbd5e1;
margin-bottom:20px;
}

.chat-box{
padding:15px;
border-radius:15px;
background:#1e293b;
margin-bottom:10px;
}

.stChatMessage{
border-radius:15px;
padding:10px;
}

.stChatInput input{
border-radius:25px !important;
border:2px solid #38bdf8 !important;
padding:12px !important;
background:#1e293b;
color:white;
}

.stButton>button{
background:#38bdf8;
color:white;
border-radius:20px;
font-weight:bold;
width:100%;
}

footer{
visibility:hidden;
}

</style>
""", unsafe_allow_html=True)

# ==========================
# Header
# ==========================
st.markdown(
"""
<div class="main-title">
🤖 My Chatbot
</div>

<div class="sub-title">
AI Assistant Powered by OpenRouter
</div>
""",
unsafe_allow_html=True)

# ==========================
# Sidebar
# ==========================
with st.sidebar:

    st.title("⚙️ My Chatbot")

    st.write("### Features")

    st.write("""
✅ AI Chat

✅ Fast Responses

✅ OpenRouter API

✅ Chat History

✅ Beautiful UI
""")

    if st.button("🗑 Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# ==========================
# Chat History
# ==========================
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:

    avatar = "🤖" if message["role"]=="assistant" else "👤"

    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# ==========================
# Chat Input
# ==========================
prompt = st.chat_input("Type your message here...")

if prompt:

    st.session_state.messages.append(
        {"role":"user","content":prompt}
    )

    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🤖"):

        with st.spinner("Thinking..."):

            try:

                response = client.chat.completions.create(
                    model="openai/gpt-4o-mini",
                    messages=st.session_state.messages
                )

                answer = response.choices[0].message.content

            except Exception as e:

                answer = f"❌ {e}"

            st.markdown(answer)

    st.session_state.messages.append(
        {
            "role":"assistant",
            "content":answer
        }
    )

# ==========================
# Footer
# ==========================
st.markdown(
"""
<hr>

<center>
Made with ❤️ using Streamlit + OpenRouter
</center>
""",
unsafe_allow_html=True
)