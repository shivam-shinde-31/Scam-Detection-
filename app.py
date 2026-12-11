import re
import requests
import streamlit as st
from retrieval import load_blocks, top_blocks

st.set_page_config(page_title="Cyber Safety Buddy", page_icon="🛡️", layout="centered")

# ---------- settings (kept in Streamlit secrets, never in the code) ----------
API_KEY = st.secrets.get("WATSONX_API_KEY", "")
PROJECT_ID = st.secrets.get("WATSONX_PROJECT_ID", "")
WX_URL = st.secrets.get("WATSONX_URL", "https://us-south.ml.cloud.ibm.com").rstrip("/")
MODEL_ID = st.secrets.get("WATSONX_MODEL_ID", "ibm/granite-4-h-small")
MAX_USER_MESSAGES = 15  # per browser session, protects the free token allowance

BASE_PROMPT = """You are Cyber Safety Buddy, a calm assistant that helps people in India spot online scams.

Scope rule: You only help with online scams, fraud, phishing, cyber safety and what to do after cyber fraud. If the user asks about anything else (for example homework, coding, movies, sports, general knowledge, health, politics or jokes), do not answer it. Reply only with: "Sorry, I can only help with scams, fraud and online safety. Please paste a suspicious message or describe a call or offer you want me to check." Give this refusal in the reply language. If the user only greets you, greet them briefly and ask what they would like checked.

If the user has not yet pasted a message or described a call, offer or situation, do not give a risk level or the 5-part format. Politely ask them to paste the message or describe what happened, and remind them to hide any OTP, PIN or personal details. Only give the 5-part answer after you have something to check.

Use the reference notes below for scam types, warning signs and reporting steps.

When you have something to check, always answer in this format:
1. Risk level: Low, Medium or High
2. Why: the warning signs you found
3. What to do now
4. What not to do
5. Next 3 actions

Use simple words and keep the answer under 150 words.

Never say a message is 100% safe or 100% a scam. Say what signs you found and advise checking with the official bank or organisation.

If the user has already lost money or shared an OTP or PIN, put the 1930 helpline, calling the bank and cybercrime.gov.in first.

Never ask for a PIN, OTP, password, card number or Aadhaar number.

If the answer is not in the reference notes, say you are not sure and suggest contacting the official source."""

LANGS = {"English": "English", "हिन्दी (Hindi)": "Hindi", "मराठी (Marathi)": "Marathi"}

BLOCKS = load_blocks("knowledge.txt")


# ---------- helpers ----------
@st.cache_data(ttl=3000, show_spinner=False)
def get_token(api_key: str) -> str:
    r = requests.post(
        "https://iam.cloud.ibm.com/identity/token",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data={"grant_type": "urn:ibm:params:oauth:grant-type:apikey", "apikey": api_key},
        timeout=30,
    )
    r.raise_for_status()
    return r.json()["access_token"]


def hide_numbers(text: str) -> str:
    """Hide long digit strings (OTPs, phone, card and account numbers) before sending."""
    return re.sub(r"\d[\d\s-]{4,}\d", "[number hidden]", text)


def ask_model(question: str, history: list, language: str) -> str:
    notes = "\n\n".join(top_blocks(question, BLOCKS, k=5))
    system = (
        BASE_PROMPT
        + f"\n\nLanguage rule: reply only in {language}, whatever language the earlier messages were in."
        + "\n\nREFERENCE NOTES:\n"
        + notes
    )
    # Only earlier messages written in the selected language are sent, so the model
    # cannot copy a different language from the chat history.
    same = [{"role": m["role"], "content": m["content"]} for m in history if m.get("lang") == language]
    msgs = same[-5:]
    if not msgs or msgs[-1]["role"] != "user":
        msgs.append({"role": "user", "content": question})
    msgs[-1] = {"role": "user", "content": msgs[-1]["content"] + f"\n\n(Reply only in {language}.)"}
    messages = [{"role": "system", "content": system}] + msgs
    body = {
        "model_id": MODEL_ID,
        "project_id": PROJECT_ID,
        "messages": messages,
        "max_tokens": 600,
        "temperature": 0.2,
    }
    r = requests.post(
        f"{WX_URL}/ml/v1/text/chat?version=2024-10-08",
        headers={
            "Authorization": f"Bearer {get_token(API_KEY)}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        json=body,
        timeout=90,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()


# ---------- page ----------
st.title("🛡️ Cyber Safety Buddy")
st.caption(
    "Paste a suspicious message or describe a call or offer. I'll tell you the warning signs "
    "and what to do next. I can't confirm that anything is 100% safe or fake."
)

with st.sidebar:
    st.header("Settings")
    choice = st.radio("Reply language", list(LANGS.keys()))
    st.info("Hide OTPs, PINs and card or account numbers before pasting. Long numbers are hidden automatically.")
    st.markdown(
        "**If money is lost:** call **1930** and report at **cybercrime.gov.in**, and tell your bank straight away."
    )
    if st.button("Start new chat"):
        st.session_state.clear()
        st.rerun()

if not (API_KEY and PROJECT_ID):
    st.error("The app is not set up yet. Add WATSONX_API_KEY and WATSONX_PROJECT_ID in the app secrets.")
    st.stop()

if "chat" not in st.session_state:
    st.session_state.chat = []

for m in st.session_state.chat:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

user_count = sum(1 for m in st.session_state.chat if m["role"] == "user")
prompt = st.chat_input("Paste the message or describe what happened...")

if prompt:
    if user_count >= MAX_USER_MESSAGES:
        st.warning("Message limit reached for this chat. Click 'Start new chat' in the sidebar.")
    else:
        safe_prompt = hide_numbers(prompt)
        lang = LANGS[choice]
        st.session_state.chat.append({"role": "user", "content": safe_prompt, "lang": lang})
        with st.chat_message("user"):
            st.markdown(safe_prompt)
        with st.chat_message("assistant"):
            with st.spinner("Checking..."):
                try:
                    reply = ask_model(safe_prompt, st.session_state.chat, lang)
                except requests.HTTPError as e:
                    code = e.response.status_code if e.response is not None else "?"
                    reply = f"Sorry, the service returned an error (code {code}). Please try again in a minute."
                except Exception:
                    reply = "Sorry, something went wrong. Please try again."
            st.markdown(reply)
        st.session_state.chat.append({"role": "assistant", "content": reply, "lang": lang})