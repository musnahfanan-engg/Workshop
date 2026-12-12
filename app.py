import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st
from openai import OpenAI


CHAT_DIR = Path("chats")
CHAT_DIR.mkdir(parents=True, exist_ok=True)

MODELS = {
    "GPT-4o Mini": "openai/gpt-4o-mini",
    "Claude Haiku": "anthropic/claude-haiku-5.5",
}


def get_secret(name):
    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name)


def get_api_key():
    return get_secret("OPENROUTER_API_KEY")


def format_timestamp(value):
    try:
        dt = datetime.fromisoformat(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone().strftime("%b %d, %I:%M %p")
    except (TypeError, ValueError):
        return "New chat"


def conversation_title(messages):
    for message in messages:
        if message["role"] == "user":
            text = " ".join(message["content"].split())
            return text[:36] + ("..." if len(text) > 36 else "")
    return "New chat"


def load_conversations():
    conversations = []
    for path in CHAT_DIR.glob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and "messages" in data:
                data["_filename"] = path.name
                data["title"] = data.get("title") or conversation_title(data["messages"])
                conversations.append(data)
        except (json.JSONDecodeError, OSError):
            continue
    return sorted(
        conversations,
        key=lambda item: item.get("updated_at", ""),
        reverse=True,
    )


def save_conversation(conversation):
    filename = conversation["_filename"]
    payload = dict(conversation)
    payload.pop("_filename", None)
    (CHAT_DIR / filename).write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def new_conversation():
    conversation_id = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:8]
    now = datetime.now(timezone.utc).isoformat()
    conversation = {
        "_filename": f"{conversation_id}.json",
        "title": "New chat",
        "messages": [],
        "system_prompt": "You are a helpful assistant.",
        "model": "openai/gpt-4o-mini",
        "stream": True,
        "created_at": now,
        "updated_at": now,
    }
    save_conversation(conversation)
    st.session_state.conversation = conversation


def delete_conversation(filename):
    path = CHAT_DIR / filename
    if path.exists():
        path.unlink()


st.set_page_config(
    page_title="GhousiaWomenPower-GPT",
    page_icon="GW",
    layout="wide",
)

st.markdown(
    """
    <style>
    [data-testid="stAppViewContainer"] { background: var(--background-color); }
    [data-testid="stSidebar"] { border-right: 1px solid rgba(128,128,128,.18); }
    [data-testid="stChatMessage"] { background: transparent; }
    [data-testid="stChatMessageAvatarUser"],
    [data-testid="stChatMessageAvatarAssistant"] { display: none; }
    [data-testid="stChatMessageContent"] { width: 100%; }
    .stChatMessage .stMarkdown {
        max-width: 78%;
        padding: 11px 14px;
        border-radius: 16px;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageUser"]) .stMarkdown {
        margin-left: auto;
        background: #0f74d4;
        color: white;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAssistant"]) .stMarkdown {
        background: rgba(128,128,128,.12);
    }
    [data-testid="stChatInput"] { border: 1px solid rgba(128,128,128,.25); border-radius: 18px; }
    .sidebar-title { font-size: 1.1rem; font-weight: 700; margin: 0 0 12px; }
    .chat-meta { color: var(--secondary-text-color); font-size: .78rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


if "conversation" not in st.session_state:
    conversations = load_conversations()
    if conversations:
        st.session_state.conversation = conversations[0]
    else:
        new_conversation()


with st.sidebar:
    st.markdown('<div class="sidebar-title">GhousiaWomenPower-GPT</div>', unsafe_allow_html=True)

    if st.button("＋ New chat", use_container_width=True, type="primary"):
        new_conversation()
        st.rerun()

    st.subheader("Recents")
    conversations = load_conversations()
    if conversations:
        labels = [
            f"{item['title']}  ·  {format_timestamp(item.get('updated_at'))}"
            for item in conversations
        ]
        selected_index = next(
            (
                index
                for index, item in enumerate(conversations)
                if item["_filename"] == st.session_state.conversation["_filename"]
            ),
            0,
        )
        selected_label = st.radio(
            "Conversation",
            labels,
            index=selected_index,
            label_visibility="collapsed",
        )
        selected_conversation = conversations[labels.index(selected_label)]
        if selected_conversation["_filename"] != st.session_state.conversation["_filename"]:
            st.session_state.conversation = selected_conversation
            st.rerun()
    else:
        st.caption("No saved chats yet")

    st.divider()
    st.subheader("Settings")

    model_label = st.selectbox(
        "Model",
        options=list(MODELS.keys()),
        index=list(MODELS.values()).index(
            st.session_state.conversation.get("model", "openai/gpt-4o-mini")
        )
        if st.session_state.conversation.get("model") in MODELS.values()
        else 0,
    )
    st.session_state.conversation["model"] = MODELS[model_label]

    st.session_state.conversation["stream"] = st.toggle(
        "Stream responses",
        value=st.session_state.conversation.get("stream", True),
    )

    system_prompt = st.text_area(
        "System prompt",
        value=st.session_state.conversation.get(
            "system_prompt", "You are a helpful assistant."
        ),
        height=140,
    )
    if st.button("Save", use_container_width=True):
        st.session_state.conversation["system_prompt"] = system_prompt
        st.session_state.conversation["updated_at"] = datetime.now(timezone.utc).isoformat()
        save_conversation(st.session_state.conversation)
        st.success("Saved for this chat")

    st.divider()
    if st.button("Delete current chat", use_container_width=True):
        st.session_state.confirm_delete = True

    if st.session_state.get("confirm_delete"):
        st.warning("Delete this conversation permanently?")
        if st.button("Yes, delete", use_container_width=True):
            filename = st.session_state.conversation["_filename"]
            delete_conversation(filename)
            st.session_state.confirm_delete = False
            remaining = load_conversations()
            if remaining:
                st.session_state.conversation = remaining[0]
            else:
                new_conversation()
            st.rerun()
        if st.button("Cancel", use_container_width=True):
            st.session_state.confirm_delete = False
            st.rerun()


conversation = st.session_state.conversation
for message in conversation["messages"]:
    if message["role"] in ("user", "assistant"):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


prompt = st.chat_input("Message GhousiaWomenPower-GPT")
if prompt:
    conversation["messages"].append({"role": "user", "content": prompt})
    conversation["title"] = conversation_title(conversation["messages"])
    conversation["updated_at"] = datetime.now(timezone.utc).isoformat()
    save_conversation(conversation)

    with st.chat_message("user"):
        st.markdown(prompt)

    api_key = get_api_key()
    if not api_key:
        response_text = "OPENROUTER_API_KEY is not configured. Add it to `.streamlit/secrets.toml` or set it as an environment variable."
    else:
        try:
            client = OpenAI(
                api_key=api_key,
                base_url="https://openrouter.ai/api/v1",
            )
            request_messages = [
                {
                    "role": "system",
                    "content": conversation.get(
                        "system_prompt", "You are a helpful assistant."
                    ),
                }
            ] + [
                {"role": message["role"], "content": message["content"]}
                for message in conversation["messages"]
                if message["role"] in ("user", "assistant")
            ]

            if conversation.get("stream", True):
                with st.chat_message("assistant"):
                    placeholder = st.empty()
                    response_text = ""
                    stream = client.chat.completions.create(
                        model=conversation["model"],
                        messages=request_messages,
                        stream=True,
                    )
                    for chunk in stream:
                        delta = chunk.choices[0].delta.content
                        if delta:
                            response_text += delta
                            placeholder.markdown(response_text)
            else:
                completion = client.chat.completions.create(
                    model=conversation["model"],
                    messages=request_messages,
                    stream=False,
                )
                response_text = completion.choices[0].message.content or ""
                with st.chat_message("assistant"):
                    st.markdown(response_text)
        except Exception as exc:
            response_text = f"Could not complete the request: {exc}"
            with st.chat_message("assistant"):
                st.markdown(response_text)

    conversation["messages"].append({"role": "assistant", "content": response_text})
    conversation["title"] = conversation_title(conversation["messages"])
    conversation["updated_at"] = datetime.now(timezone.utc).isoformat()
    save_conversation(conversation)
