"""
pages/agentchat.py
------------------
AI Agent Chat — natural-language interface to SpectrumAgent (Ollama/LLM).
Supports multi-turn conversation with full history context.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from utils.api import send_chat

# ── Header ────────────────────────────────────────────────────────
st.markdown("""
<div class="page-enter">
  <div style="display:flex;align-items:center;gap:12px;margin-bottom:4px;">
    <span class="live-dot"></span>
    <h1 style="margin:0;font-size:26px;letter-spacing:0.18em;color:#edf2f7;">
      AI AGENT CHAT
    </h1>
  </div>
  <p style="color:#718096;font-size:13px;margin:0 0 24px 22px;">
    Natural-language threat analysis powered by Ollama / LLM
  </p>
</div>
""", unsafe_allow_html=True)

# ── Session state ──────────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []
if "chat_session_id" not in st.session_state:
    st.session_state["chat_session_id"] = "operator-session-001"

# ── Session controls ───────────────────────────────────────────────
col_sess, col_clear = st.columns([3, 1])
with col_sess:
    session_id = st.text_input(
        "Session ID",
        value=st.session_state["chat_session_id"],
        label_visibility="collapsed",
        placeholder="Session ID",
    )
    st.session_state["chat_session_id"] = session_id
with col_clear:
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state["chat_history"] = []
        st.rerun()

# ── Suggested prompts ─────────────────────────────────────────────
st.markdown('<div style="margin-bottom:8px;color:#718096;font-size:12px;">💡 Quick prompts:</div>',
            unsafe_allow_html=True)
suggestions = [
    "Are there any jamming signals today?",
    "Summarise recent drone detections",
    "What is the current threat level?",
    "Explain the latest alert",
    "What frequencies are most affected?",
]
cols = st.columns(len(suggestions))
for i, s in enumerate(suggestions):
    with cols[i]:
        if st.button(s, key=f"sugg_{i}", use_container_width=True):
            st.session_state["_pending_message"] = s

# ── Chat messages ──────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
chat_container = st.container()

with chat_container:
    if not st.session_state["chat_history"]:
        st.markdown("""
        <div style="text-align:center;padding:40px;color:#4a5568;">
          <div style="font-size:48px;margin-bottom:12px;">🤖</div>
          <div style="font-size:14px;">Ask the SpectrumAgent anything about detected signals,
          threat levels, or anomaly patterns.</div>
        </div>""", unsafe_allow_html=True)
    else:
        for turn in st.session_state["chat_history"]:
            role = turn.get("role", "user")
            content = turn.get("content", "")
            if role == "user":
                st.markdown(f"""
                <div style="display:flex;justify-content:flex-end;margin-bottom:12px;">
                  <div style="max-width:75%;background:var(--bg-tertiary);
                              border:1px solid var(--border-accent);border-radius:12px 12px 2px 12px;
                              padding:12px 16px;font-size:13px;color:var(--text-primary);">
                    {content}
                  </div>
                </div>""", unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style="display:flex;justify-content:flex-start;margin-bottom:12px;">
                  <div style="margin-right:8px;font-size:20px;">🤖</div>
                  <div style="max-width:75%;background:var(--bg-secondary);
                              border:1px solid var(--border-subtle);border-left:3px solid var(--accent-cyan);
                              border-radius:2px 12px 12px 12px;padding:12px 16px;
                              font-size:13px;color:var(--text-primary);line-height:1.6;">
                    {content}
                  </div>
                </div>""", unsafe_allow_html=True)

# ── Input bar ─────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)

# Handle suggested prompt
default_input = st.session_state.pop("_pending_message", "")

with st.form("chat_form", clear_on_submit=True):
    col_msg, col_send = st.columns([5, 1])
    with col_msg:
        message = st.text_input(
            "Message",
            value=default_input,
            placeholder="Ask the SpectrumAgent…",
            label_visibility="collapsed",
        )
    with col_send:
        submitted = st.form_submit_button("Send 🚀", use_container_width=True)

if submitted and message.strip():
    # Add user message to history
    st.session_state["chat_history"].append({"role": "user", "content": message.strip()})

    # Build history for API (exclude latest — API gets it via message field)
    api_history = st.session_state["chat_history"][:-1]

    with st.spinner("SpectrumAgent is thinking…"):
        response = send_chat(
            message=message.strip(),
            session_id=st.session_state["chat_session_id"],
            history=api_history,
        )

    if response:
        agent_reply = response.get("response", "⚠️ No response received.")
        st.session_state["chat_history"].append({"role": "assistant", "content": agent_reply})
    else:
        st.session_state["chat_history"].append({
            "role": "assistant",
            "content": "⚠️ The AI Agent is unavailable. Ensure Ollama is running on the backend."
        })

    st.rerun()

# ── Chat export ────────────────────────────────────────────────────
if st.session_state["chat_history"]:
    st.markdown("<br>", unsafe_allow_html=True)
    chat_text = "\n\n".join(
        f"{t['role'].upper()}: {t['content']}"
        for t in st.session_state["chat_history"]
    )
    st.download_button(
        "⬇️ Export conversation",
        data=chat_text.encode(),
        file_name=f"spectrum_chat_{session_id}.txt",
        mime="text/plain",
    )
