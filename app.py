# ============================================================
#  app.py — Entry point
# ============================================================

import time
from datetime import datetime

import streamlit as st
from ollama import chat

from config import AVATARS, THEMES
from db import (
    create_database, create_session, load_all_sessions,
    load_history, save_message, touch_session,
)
from ui import inject_css, render_header, render_empty_state, render_messages, render_sidebar

# ─────────────────────────────────────────────────────────────
# Page config
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────
# Bootstrap
# ─────────────────────────────────────────────────────────────
create_database()

# ─────────────────────────────────────────────────────────────
# Session state
# ─────────────────────────────────────────────────────────────
if "sessions"       not in st.session_state:
    st.session_state.sessions      = load_all_sessions()
if "theme"          not in st.session_state:
    st.session_state.theme         = "dark"
if "custom_colors"  not in st.session_state:
    st.session_state.custom_colors = {}
if "stop_generation" not in st.session_state:
    st.session_state.stop_generation = False

if "active_id" not in st.session_state \
        or st.session_state.active_id not in st.session_state.sessions:
    if st.session_state.sessions:
        st.session_state.active_id = list(st.session_state.sessions.keys())[-1]
    else:
        sid = create_session()
        st.session_state.sessions  = load_all_sessions()
        st.session_state.active_id = sid

active_id = st.session_state.active_id

if "loaded_session" not in st.session_state \
        or st.session_state.loaded_session != active_id:
    st.session_state.messages       = load_history(active_id)
    st.session_state.loaded_session = active_id

# ─────────────────────────────────────────────────────────────
# Theme — merge base + any custom overrides
# ─────────────────────────────────────────────────────────────
theme = {**THEMES[st.session_state.theme], **st.session_state.custom_colors}
inject_css(theme)

# ─────────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────────
model, temperature, system_prompt = render_sidebar()

# ─────────────────────────────────────────────────────────────
# Main area
# ─────────────────────────────────────────────────────────────
render_header()

if not st.session_state.messages:
    render_empty_state()

render_messages()

# ─────────────────────────────────────────────────────────────
# Inference helpers
# ─────────────────────────────────────────────────────────────
def stream_reply(model, system_prompt, temperature, history):
    chat_msgs = [{"role": "system", "content": system_prompt}]
    for m in history:
        chat_msgs.append({"role": m["role"], "content": m["content"]})

    placeholder     = st.empty()
    stop_col        = st.columns([1, 4])[0]
    reply           = ""
    start           = time.time()

    st.session_state.stop_generation = False

    with stop_col:
        st.markdown("<div class='stop-btn'>", unsafe_allow_html=True)
        stop_pressed = st.button("⏹ Stop", key="stop_btn")
        st.markdown("</div>", unsafe_allow_html=True)

    if stop_pressed:
        st.session_state.stop_generation = True

    try:
        stream = chat(
            model=model,
            messages=chat_msgs,
            options={"temperature": temperature},
            stream=True,
        )
        for chunk in stream:
            if st.session_state.stop_generation:
                break
            reply += chunk["message"]["content"]
            placeholder.markdown(reply + "▌")
        placeholder.markdown(reply)
    except Exception as exc:
        reply = f"⚠ Error: {exc}"
        placeholder.markdown(reply)

    return reply, time.time() - start


def save_assistant_msg(reply, duration):
    save_message(active_id, "assistant", reply, duration_sec=duration)
    st.session_state.messages.append({
        "role":     "assistant",
        "content":  reply,
        "time":     datetime.now().strftime("%H:%M"),
        "duration": duration,
    })

# ─────────────────────────────────────────────────────────────
# Regenerate
# ─────────────────────────────────────────────────────────────
if st.session_state.get("regenerate"):
    st.session_state.regenerate = False
    with st.chat_message("assistant", avatar=AVATARS["assistant"]):
        reply, dur = stream_reply(model, system_prompt, temperature,
                                  st.session_state.messages)
    save_assistant_msg(reply, dur)
    st.rerun()

# ─────────────────────────────────────────────────────────────
# User input
# ─────────────────────────────────────────────────────────────
voice_text = st.session_state.pop("voice_text", "")
prompt     = st.chat_input("Ask me anything…") or voice_text or None

if prompt:

    current_title = st.session_state.sessions[active_id]["title"]
    new_title     = (prompt[:30] + ("…" if len(prompt) > 30 else "")) \
                    if current_title == "New Chat" else None

    save_message(active_id, "user", prompt)
    touch_session(active_id, title=new_title, model=model)
    st.session_state.sessions = load_all_sessions()
    st.session_state.messages.append({
        "role":    "user",
        "content": prompt,
        "time":    datetime.now().strftime("%H:%M"),
    })

    with st.chat_message("user", avatar=AVATARS["user"]):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar=AVATARS["assistant"]):
        reply, dur = stream_reply(model, system_prompt, temperature,
                                  st.session_state.messages)

    save_assistant_msg(reply, dur)
    st.rerun()
