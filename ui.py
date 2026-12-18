# ============================================================
#  ui.py — CSS, sidebar, chat rendering
# ============================================================

import streamlit as st

from config import AVATARS, MODELS, THEMES
from db import (
    create_session, load_all_sessions, load_history,
    rename_session, duplicate_session, delete_chat,
    clear_history, delete_messages_from, search_sessions,
    touch_session,
)


# ── CSS ───────────────────────────────────────────────────────

def inject_css(t: dict) -> None:
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

* {{ font-family: 'Inter', sans-serif; }}

.stApp {{
    background: {t['bg']};
}}
#MainMenu, footer, header {{ visibility: hidden; }}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {{
    background: {t['sidebar_bg']};
    border-right: 1px solid {t['border']};
    padding-top: 0 !important;
}}
section[data-testid="stSidebar"] > div {{
    padding-top: 1.5rem;
}}
[data-testid="collapsedControl"] {{ display: none !important; }}
section[data-testid="stSidebar"],
section[data-testid="stSidebar"][aria-expanded="false"] {{
    min-width: 300px !important;
    max-width: 300px !important;
    transform: translateX(0) !important;
    visibility: visible !important;
}}

/* Sidebar text */
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span {{ color: {t['text']} !important; }}

/* ── Header ── */
.app-header {{
    text-align: center;
    padding: 2rem 0 0.5rem 0;
}}
.app-title {{
    font-size: 2.4rem;
    font-weight: 700;
    color: {t['text']};
    letter-spacing: -0.5px;
    margin: 0;
}}
.app-title span {{ color: {t['accent']}; }}
.app-subtitle {{
    color: {t['sub']};
    font-size: 0.85rem;
    margin-top: 4px;
}}
.header-line {{
    height: 1px;
    background: linear-gradient(90deg, transparent, {t['accent']}55, transparent);
    margin: 1rem 0 1.5rem 0;
    border: none;
}}

/* ── Sidebar sections ── */
.sidebar-section {{
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: {t['sub']} !important;
    padding: 0.75rem 0 0.25rem 0;
    margin-top: 0.5rem;
}}

/* ── Model badge ── */
.model-badge {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: {t['badge_bg']};
    color: {t['badge_text']};
    border: 1px solid {t['accent']}44;
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 12px;
    font-weight: 500;
    margin-top: 6px;
}}
.model-badge::before {{
    content: '';
    width: 7px; height: 7px;
    background: {t['success']};
    border-radius: 50%;
    display: inline-block;
}}

/* ── Stat cards ── */
.stat-row {{ display: flex; gap: 8px; margin: 0.75rem 0; }}
.stat-card {{
    flex: 1;
    background: {t['card_bg']};
    border: 1px solid {t['border']};
    border-radius: 10px;
    padding: 10px 12px;
}}
.stat-card .label {{
    color: {t['sub']};
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    font-weight: 600;
}}
.stat-card .value {{
    color: {t['text']};
    font-size: 22px;
    font-weight: 700;
    line-height: 1.2;
}}

/* ── Buttons ── */
.stButton > button {{
    border-radius: 8px !important;
    background: {t['accent']} !important;
    color: white !important;
    border: none !important;
    font-weight: 500 !important;
    font-size: 13px !important;
    padding: 7px 12px !important;
    transition: all 0.15s ease !important;
    width: 100% !important;
}}
.stButton > button:hover {{
    background: {t['accent_hover']} !important;
    box-shadow: 0 4px 15px {t['accent_glow']} !important;
    transform: translateY(-1px) !important;
}}

/* ── Stop button ── */
.stop-btn > button {{
    background: #dc2626 !important;
    font-size: 13px !important;
}}
.stop-btn > button:hover {{
    background: #b91c1c !important;
    box-shadow: 0 4px 15px #dc262644 !important;
}}

/* ── Session list ── */
div[data-testid="stHorizontalBlock"] {{
    gap: 4px !important;
    align-items: center !important;
}}
div[data-testid="stHorizontalBlock"] .stButton > button {{
    padding: 0px 4px !important;
    font-size: 13px !important;
    border-radius: 6px !important;
    background: transparent !important;
    color: {t['sub']} !important;
    border: none !important;
    width: 100% !important;
    height: 32px !important;
    line-height: 32px !important;
    min-height: unset !important;
}}
div[data-testid="stHorizontalBlock"] .stButton > button:hover {{
    background: {t['accent']}22 !important;
    color: {t['accent']} !important;
    border: none !important;
    transform: none !important;
    box-shadow: none !important;
}}

/* ── Chat messages ── */
.stChatMessage {{
    border-radius: 14px !important;
    padding: 14px 16px !important;
    margin-bottom: 8px !important;
    border: 1px solid {t['border']} !important;
}}
div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {{
    background: {t['user_bubble']} !important;
}}
div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) {{
    background: {t['assist_bubble']} !important;
}}

/* ── Chat input ── */
.stChatInputContainer {{
    border-radius: 12px !important;
    border: 1px solid {t['accent']}66 !important;
    background: {t['card_bg']} !important;
}}
.stChatInputContainer textarea {{
    color: {t['text']} !important;
    background: {t['card_bg']} !important;
}}
.stChatInputContainer button {{
    background: {t['accent']} !important;
    border-radius: 8px !important;
}}

/* ── Meta / timestamps ── */
.msg-meta {{
    color: {t['meta']};
    font-size: 11px;
    margin-top: 6px;
    display: flex;
    gap: 8px;
    align-items: center;
}}

/* ── Empty state ── */
.empty-state {{
    text-align: center;
    color: {t['sub']};
    margin-top: 100px;
    padding: 2rem;
}}
.empty-icon {{ font-size: 52px; margin-bottom: 12px; }}
.empty-title {{ font-size: 1.1rem; font-weight: 600; color: {t['text']}; }}
.empty-sub {{ font-size: 0.85rem; margin-top: 6px; }}

/* ── Expander ── */
details summary {{
    color: {t['text']} !important;
    font-size: 13px !important;
    font-weight: 500 !important;
}}

/* ── Scrollbar ── */
::-webkit-scrollbar {{ width: 4px; }}
::-webkit-scrollbar-track {{ background: transparent; }}
::-webkit-scrollbar-thumb {{ background: {t['border']}; border-radius: 4px; }}
</style>
""", unsafe_allow_html=True)


# ── Header ────────────────────────────────────────────────────

def render_header() -> None:
    st.markdown("""
    <div class='app-header'>
        <div class='app-title'>🤖 AI <span>Chatbot</span></div>
        <div class='app-subtitle'>Powered by Ollama · Running locally</div>
    </div>
    <hr class='header-line'>
    """, unsafe_allow_html=True)


def render_empty_state() -> None:
    st.markdown("""
    <div class='empty-state'>
        <div class='empty-icon'>💬</div>
        <div class='empty-title'>Start a conversation</div>
        <div class='empty-sub'>Ask me anything — I'm running locally on your machine.</div>
    </div>
    """, unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────────────

def render_sidebar() -> tuple:
    """Returns (model, temperature, system_prompt)."""
    with st.sidebar:

        # ── Model ─────────────────────────────────────────────
        st.markdown("<div class='sidebar-section'>Model</div>", unsafe_allow_html=True)
        model = st.selectbox("Choose Model", MODELS, label_visibility="collapsed")
        st.session_state.selected_model = model
        st.markdown(f"<div class='model-badge'>{model}</div>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Generation options ────────────────────────────────
        with st.expander("⚙ Generation Options"):
            temperature   = st.slider("Temperature", 0.0, 1.5, 0.7, 0.1)
            system_prompt = st.text_area(
                "System Prompt", value="You are a helpful assistant.", height=80
            )

        # ── Voice input ───────────────────────────────────────
        with st.expander("🎙 Voice Input"):
            st.caption("Chrome only · Click Start, speak, text goes into chat box.")
            st.components.v1.html("""
<style>
  body { margin: 0; background: transparent; }
  button {
    width: 100%; padding: 9px; border-radius: 8px;
    background: #7c3aed; color: white; border: none;
    font-size: 13px; font-weight: 600; cursor: pointer;
    font-family: Inter, sans-serif;
  }
  button.active { background: #dc2626; }
  #msg { margin-top: 7px; font-size: 12px; color: #7c85a8; min-height: 16px; font-family: Inter, sans-serif; }
</style>
<button id="btn" onclick="toggle()">🎙 Start Speaking</button>
<div id="msg"></div>
<script>
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  let rec, on = false;
  function toggle() {
    if (!SR) { document.getElementById('msg').innerText = '❌ Use Chrome for voice input.'; return; }
    on ? rec.stop() : start();
  }
  function start() {
    rec = new SR();
    rec.lang = 'en-US';
    rec.interimResults = false;
    rec.onstart = () => {
      on = true;
      document.getElementById('btn').textContent = '⏹ Stop';
      document.getElementById('btn').classList.add('active');
      document.getElementById('msg').innerText = '🔴 Listening…';
    };
    rec.onresult = (e) => {
      const text = e.results[0][0].transcript;
      document.getElementById('msg').innerText = '✅ ' + text;
      const ta = window.parent.document.querySelector('textarea[data-testid="stChatInputTextArea"]');
      if (ta) {
        const setter = Object.getOwnPropertyDescriptor(window.parent.HTMLTextAreaElement.prototype, 'value').set;
        setter.call(ta, text);
        ta.dispatchEvent(new Event('input', { bubbles: true }));
        ta.focus();
      }
    };
    rec.onerror = (e) => { document.getElementById('msg').innerText = '⚠ ' + e.error; };
    rec.onend = () => {
      on = false;
      document.getElementById('btn').textContent = '🎙 Start Speaking';
      document.getElementById('btn').classList.remove('active');
    };
    rec.start();
  }
</script>
""", height=100)

        # ── Theme ─────────────────────────────────────────────
        st.markdown("<div class='sidebar-section'>Theme</div>", unsafe_allow_html=True)
        current = st.session_state.get("theme", "dark")
        choice  = st.radio("Theme", ["dark", "light"],
                           index=0 if current == "dark" else 1,
                           horizontal=True, label_visibility="collapsed")
        if choice != current:
            st.session_state.theme = choice
            st.session_state.custom_colors = {}   # reset overrides on theme switch
            st.rerun()

        with st.expander("🎨 Customize Colors"):
            t_base = THEMES[st.session_state.get("theme", "dark")]
            cc     = st.session_state.get("custom_colors", {})

            def picker(label, key):
                val = st.color_picker(label, cc.get(key, t_base[key]), key=f"cp_{key}")
                if val != t_base[key]:
                    cc[key] = val
                st.session_state.custom_colors = cc

            picker("Accent",           "accent")
            picker("Card background",  "card_bg")
            picker("User bubble",      "user_bubble")
            picker("Assistant bubble", "assist_bubble")
            picker("Text",             "text")
            picker("Subtext",          "sub")
            picker("Border",           "border")

            if st.button("↺ Reset to defaults", key="reset_colors"):
                st.session_state.custom_colors = {}
                st.rerun()

        # ── Chats ─────────────────────────────────────────────
        st.markdown("<div class='sidebar-section'>Chats</div>", unsafe_allow_html=True)

        if st.button("＋ New Chat"):
            _switch_to(create_session())
            st.rerun()

        search_q  = st.text_input("Search", placeholder="Search chats…", label_visibility="collapsed")
        match_ids = search_sessions(search_q) if search_q else None

        for sid, sess in reversed(list(st.session_state.sessions.items())):
            if match_ids is not None and sid not in match_ids:
                continue
            _render_session_row(sid, sess)

        # ── Stats + actions ───────────────────────────────────
        _render_stats_and_actions()

    return model, temperature, system_prompt


# ── Session rows ──────────────────────────────────────────────

def _render_session_row(sid: str, sess: dict) -> None:
    active_id = st.session_state.active_id

    if st.session_state.get("renaming_id") == sid:
        new_title = st.text_input("Rename", value=sess["title"], key=f"ri_{sid}")
        rc = st.columns(2)
        if rc[0].button("Save", key=f"rsave_{sid}"):
            rename_session(sid, new_title.strip() or sess["title"])
            st.session_state.sessions = load_all_sessions()
            st.session_state.renaming_id = None
            st.rerun()
        if rc[1].button("Cancel", key=f"rcancel_{sid}"):
            st.session_state.renaming_id = None
            st.rerun()
        return

    cols  = st.columns([5, 1, 1, 1])
    label = ("📍 " if sid == active_id else "") + sess["title"]

    if cols[0].button(label, key=f"sel_{sid}", use_container_width=True):
        _switch_to(sid)
        st.rerun()
    if cols[1].button("✎", key=f"ren_{sid}", help="Rename"):
        st.session_state.renaming_id = sid
        st.rerun()
    if cols[2].button("⧉", key=f"dup_{sid}", help="Duplicate"):
        _switch_to(duplicate_session(sid))
        st.rerun()
    if cols[3].button("✕", key=f"del_{sid}", help="Delete"):
        delete_chat(sid)
        st.session_state.sessions = load_all_sessions()
        if st.session_state.active_id == sid:
            fallback = (
                list(st.session_state.sessions.keys())[-1]
                if st.session_state.sessions else create_session()
            )
            st.session_state.sessions = load_all_sessions()
            _switch_to(fallback)
        st.rerun()


# ── Stats + export + clear ────────────────────────────────────

def _render_stats_and_actions() -> None:
    msgs      = st.session_state.messages
    active_id = st.session_state.active_id
    active    = st.session_state.sessions[active_id]

    user_count = sum(1 for m in msgs if m["role"] == "user")
    est_tokens = int(sum(len(m["content"].split()) for m in msgs) * 1.3)

    st.markdown(f"""
    <div class="stat-row">
        <div class="stat-card">
            <div class="label">Messages</div>
            <div class="value">{user_count}</div>
        </div>
        <div class="stat-card">
            <div class="label">Tokens ~</div>
            <div class="value">{est_tokens}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if msgs:
        export_md = "\n\n".join(
            f"**{m['role'].capitalize()}:** {m['content']}" for m in msgs
        )
        st.download_button(
            "⬇ Export Chat",
            data=export_md,
            file_name=f"{active['title'].replace(' ', '_')}.md",
            mime="text/markdown",
            use_container_width=True,
        )

    if st.button("🧹 Clear Chat"):
        clear_history(active_id)
        st.session_state.sessions = load_all_sessions()
        st.session_state.messages = []
        st.rerun()


# ── Chat rendering ────────────────────────────────────────────

def render_messages() -> None:
    for idx, msg in enumerate(st.session_state.messages):
        with st.chat_message(msg["role"], avatar=AVATARS.get(msg["role"])):
            st.markdown(msg["content"])
            _render_meta(msg)
            if msg["role"] == "assistant":
                _render_message_actions(idx, msg)


def _render_meta(msg: dict) -> None:
    parts = []
    if "time"     in msg: parts.append(f"🕐 {msg['time']}")
    if "duration" in msg: parts.append(f"⚡ {msg['duration']:.1f}s")
    if parts:
        st.markdown(
            f"<div class='msg-meta'>{'&nbsp;&nbsp;'.join(parts)}</div>",
            unsafe_allow_html=True
        )


def _render_message_actions(idx: int, msg: dict) -> None:
    is_error = msg["content"].startswith("⚠ Error:")
    cols     = st.columns([1, 1, 1, 5])

    if cols[0].button("Copy", key=f"copy_{idx}"):
        st.toast("Select the text above and copy manually.")
    if cols[1].button("Regen", key=f"regen_{idx}"):
        _trim_and_regen(idx)
    if is_error and cols[2].button("Retry", key=f"retry_{idx}"):
        _trim_and_regen(idx)


def _trim_and_regen(from_idx: int) -> None:
    delete_messages_from(st.session_state.active_id, from_idx)
    st.session_state.messages   = st.session_state.messages[:from_idx]
    st.session_state.regenerate = True
    st.rerun()


# ── Helper ────────────────────────────────────────────────────

def _switch_to(sid: str) -> None:
    st.session_state.active_id      = sid
    st.session_state.messages       = load_history(sid)
    st.session_state.loaded_session = sid
    st.session_state.sessions       = load_all_sessions()
