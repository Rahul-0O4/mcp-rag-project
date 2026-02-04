import streamlit as st
import requests

# -------------------------------
# Config
# -------------------------------
st.set_page_config(page_title="AWS AI Chatbot", layout="centered")
BACKEND_URL = "http://localhost:8000/query"

# -------------------------------
# Header
# -------------------------------
col1, col2 = st.columns([1, 6])
with col1:
    st.image("ui/assets/aws.svg", width=70)
with col2:
    st.markdown(
        """
        <h1 style="margin-bottom:0;">AWS AI Chatbot</h1>
        <p style="color:gray; margin-top:0;">
        Ask questions about your AWS account and general tech
        </p>
        """,
        unsafe_allow_html=True
    )

# -------------------------------
# Session State
# -------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_query" not in st.session_state:
    st.session_state.pending_query = None

if "show_creds_popup" not in st.session_state:
    st.session_state.show_creds_popup = False

if "aws_credentials" not in st.session_state:
    st.session_state.aws_credentials = None  # UI remembers creds

# -------------------------------
# Intro (once)
# -------------------------------
if not st.session_state.messages:
    st.info(
        "👋 **Welcome to AWS AI Chatbot!**\n\n"
        "You can ask:\n"
        "• General questions (e.g., *What is Python?*)\n"
        "• AWS account questions (e.g., *How many S3 buckets do I have?*)\n\n"
        "🔐 For AWS queries, credentials are required once per session."
    )

# -------------------------------
# Format result
# -------------------------------
def format_result_to_text(result: dict) -> str:
    if not result:
        return "No data found."

    lines = []

    for service, data in result.items():
        if not isinstance(data, dict):
            continue

        t = data.get("type")
        v = data.get("value")

        if t == "count":
            lines.append(f"You have {v} {service.upper()} resources.")

        elif t == "list":
            if isinstance(v, list) and v:
                lines.append(f"{service.upper()} resources:\n" + "\n".join(map(str, v)))
            else:
                lines.append(f"No {service.upper()} resources found.")

        elif t == "detail":
            lines.append(f"Details for {service.upper()} resource:")
            for k, val in v.items():
                lines.append(f"• {k}: {val}")

        elif t == "error":
            lines.append(f"{service.upper()} error: {v}")

        else:
            lines.append(f"{service.upper()} info: {v}")

    return "\n".join(lines)


# -------------------------------
# Show history
# -------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# -------------------------------
# Send query helper
# -------------------------------
def send_query(query):
    payload = {"query": query}

    if st.session_state.aws_credentials:
        payload["aws_credentials"] = st.session_state.aws_credentials

    res = requests.post(BACKEND_URL, json=payload, timeout=60)

    # 🔥 Debug safety
    if res.status_code != 200:
        return {"message": f"Backend error: {res.status_code}\n{res.text}"}

    try:
        return res.json()
    except Exception:
        return {"message": f"Invalid JSON from backend:\n{res.text}"}


# -------------------------------
# Chat input
# -------------------------------
user_input = st.chat_input("Ask something about AWS or general tech...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.spinner("🤖 LLM is thinking..."):
        response = send_query(user_input)

    # Backend asks for creds
    if response.get("needs_credentials") or response.get("message") == "AWS credentials required":
        st.session_state.pending_query = user_input
        st.session_state.show_creds_popup = True
        st.rerun()

    # Normal reply
    if isinstance(response.get("result"), dict):
        bot_reply = format_result_to_text(response["result"])
    else:
        bot_reply = response.get("message", "No answer returned.")


    st.session_state.messages.append({"role": "assistant", "content": bot_reply})
    st.rerun()

# -------------------------------
# Credentials Form
# -------------------------------
if st.session_state.show_creds_popup:
    st.markdown("---")
    st.subheader("🔐 Enter AWS Credentials (Session Only)")

    access_key = st.text_input("AWS Access Key ID")
    secret_key = st.text_input("AWS Secret Access Key", type="password")
    session_token = st.text_input("AWS Session Token (optional)", type="password")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Save & Continue"):
            if not access_key or not secret_key:
                st.error("Access Key and Secret Key are required.")
            else:
                st.session_state.aws_credentials = {
                    "access_key": access_key,
                    "secret_key": secret_key,
                    "session_token": session_token
                }

                with st.spinner("🤖 Fetching AWS data..."):
                    response = send_query(st.session_state.pending_query)

                if response.get("needs_credentials"):
                    st.error("Credentials invalid or expired.")
                else:
                    if response.get("result"):
                        bot_reply = format_result_to_text(response["result"])
                    else:
                        bot_reply = response.get("message", "No answer returned.")

                    st.session_state.messages.append(
                        {"role": "assistant", "content": bot_reply}
                    )

                    st.session_state.show_creds_popup = False
                    st.session_state.pending_query = None
                    st.rerun()

    with col2:
        if st.button("Cancel"):
            st.session_state.show_creds_popup = False
            st.session_state.pending_query = None
            st.warning("Query cancelled.")
            st.rerun()
