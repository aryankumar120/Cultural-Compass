import streamlit as st
import requests
import json

st.set_page_config(
    page_title="Cultural Compass",
    page_icon="🧭",
    layout="centered"
)

st.markdown("""
    <style>
        div[data-testid="stVerticalBlock"] {
            max-width: 1100px !important;
            margin-left: auto !important;
            margin-right: auto !important;
            padding-left: 48px !important;
            padding-right: 48px !important;
            box-sizing: border-box;
        }
        div[data-testid="stVerticalBlock"] > div[style*="height: 400px"][style*="overflow"] {
            border: none !important;
            box-shadow: none !important;
            background: transparent !important;
        }
        div[style*="height: 400px"][style*="overflow"] {
            border: none !important;
            box-shadow: none !important;
            background: transparent !important;
        }
        .st-emotion-cache-10lwnxv, .st-emotion-cache-1n76uer, .st-emotion-cache-eu6p4a {
            border: none !important;
            box-shadow: none !important;
            background: transparent !important;
        }
        .message-bubble {
            display: flex;
            align-items: center;
            gap: 0.6em;
            border: none !important;
            box-shadow: none !important;
        }
        .user-message {
            background-color: #e0f7fa;
            align-self: flex-end;
            margin-left: auto;
            flex-direction: row-reverse;
        }
        .ai-message {
            background-color: #f0f0f0;
            align-self: flex-start;
            margin-right: auto;
        }
        .user-message .msg-emoji,
        .ai-message .msg-emoji {
            font-size: 1.5rem;
            margin-left: 0.7em;
            margin-right: 0.1em;
        }
        .message-bubble {
            padding: 10px 15px;
            border-radius: 20px;
            margin-bottom: 10px;
            max-width: 80%;
            word-wrap: break-word;
            color: black;
            font-size: 1.1rem;
        }
        section.stMain {
            padding-left: 0 !important;
            padding-right: 0 !important;
            margin-left: 0 !important;
            margin-right: 0 !important;
            background: transparent !important;
        }
        .stMainBlockContainer .block-container {
            max-width: 1200px !important;
            padding-left: 64px !important;
            padding-right: 64px !important;
        }
        .st-emotion-cache-mtjnbi.eht7o1d4 {
            max-width: 100% !important;
            width: 100% !important;
            padding-left: 24px !important;
            padding-right: 24px !important;
        }
        .block-container {
            margin-left: auto !important;
            margin-right: auto !important;
        }
        .st-emotion-cache-10lwnxv {
            border: none !important;
            box-shadow: none !important;
            background: transparent !important;
            padding: 0 !important;           
            height: 700px !important;        
            overflow: auto;
        }
        .st-emotion-cache-1cvow4s h1 {
            font-size: 2.75rem;
            font-weight: 700;
            padding: 0 !important;
        }
        .st-emotion-cache-mtjnbi {
            width: 100% !important;
            padding: 6rem 1rem 0rem !important;
            max-width: 736px !important;
        }

        .st-emotion-cache-1weic72 {
            margin-bottom: 0 !important;
            height: 0 !important;
            min-height: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
        }
        .st-emotion-cache-1weic72 > .st-emotion-cache-165fv6u {
            display: none !important;
        }

        .st-ba {
            min-height: 3rem !important;
            height: 3rem !important;
        }
        .message-bubble.user-message,
        .message-bubble.ai-message {
            background: transparent !important;
            color: white;
        }
    </style>
""", unsafe_allow_html=True)

# --- Backend URL Configuration ---

FASTAPI_BACKEND_URL = "http://127.0.0.1:8000" 

if "messages" not in st.session_state:
    st.session_state.messages = []

st.markdown(
    """
    <h1 style="
        font-size:3rem;
        font-weight:bold;
        color: #F5F5F5;
        text-align:left;
        letter-spacing: 1.5px;
        margin-bottom: 0.2em;
        display: inline-block;
    ">
        Cultural Compass <span style="font-size:3.2rem; vertical-align: middle;">🧭</span>
    </h1>
    """,
    unsafe_allow_html=True,
)
st.markdown("Know your taste.")


message_container = st.container(height=400)
with message_container:
    if not st.session_state.messages:
        st.markdown(
            """
            <div style="
                width: 100%;
                height: 100%;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 600px;
                ">
                <span style="
                    font-size:2.5rem;
                    font-weight:700;
                    background: linear-gradient(90deg, #2196f3 20%, #6ec6ff 80%);
                    -webkit-background-clip: text;
                    -webkit-text-fill-color: transparent;
                    background-clip: text;
                    text-fill-color: transparent;
                    display: inline-block;
                    text-align: center;
                ">
                    Hey Buddy !
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(
                f'''
                <div class="message-bubble user-message">
                    <span class="msg-emoji">👤</span>
                    <span>{msg["content"]}</span>
                </div>
                ''',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f'''
                <div class="message-bubble ai-message">
                    <span class="msg-emoji">🧭</span>
                    <span>{msg["content"]}</span>
                </div>
                ''',
                unsafe_allow_html=True
            )

def handle_input():
    user_input = st.session_state.user_input_key
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        st.session_state.messages.append({"role": "ai", "content": "Thinking..."})
        try:
            response = requests.post(f"{FASTAPI_BACKEND_URL}/recommend", json={"user_input": user_input})
            response.raise_for_status()
            result = response.json()
            ai_response_text = result.get("recommendation_text", "Sorry, I couldn't get a recommendation right now.")
        except requests.exceptions.ConnectionError:
            ai_response_text = "Could not connect to the backend. Please ensure the backend server is running."
        except requests.exceptions.HTTPError as err:
            ai_response_text = f"Backend error: {err}. Details: {response.text if hasattr(response, 'text') else 'N/A'}"
        except Exception as e:
            ai_response_text = f"An unexpected error occurred: {e}"
        st.session_state.messages[-1] = {"role": "ai", "content": ai_response_text}
        st.session_state.user_input_key = ""
        st.rerun()

st.text_input(
    "",
    key="user_input_key",
    placeholder="Enter your text",
    on_change=handle_input,
)

st.markdown(
    """
    <div style="margin-top:5px; text-align:center; color:#b0b8c1; font-size:0.95rem;">
        Powered by Google Gemini and Qloo Taste AI™. Your privacy is paramount: no personal identifying data is used.
    </div>
    """,
    unsafe_allow_html=True
)