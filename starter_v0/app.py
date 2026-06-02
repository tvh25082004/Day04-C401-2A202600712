from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

from env_loader import load_lab_env
from providers import make_provider
from tools import load_tool_declarations, to_openai_tools
from versioning import artifact_version_dict, build_artifact_version

load_lab_env(ROOT)

st.set_page_config(
    page_title="Research Agent — Day 04 Lab",
    page_icon="🩺",
    layout="wide",
)

# ── Sidebar Config ──
st.sidebar.title("🔧 Research Agent")
st.sidebar.caption("Day 04 Lab — Tool Calling")

provider_name = st.sidebar.selectbox("Provider", ["openrouter", "openai", "anthropic", "gemini"], index=0)
version_tag = st.sidebar.text_input("Version label", value="v3")
model_override = st.sidebar.text_input("Model (leave blank for default)", value="")

with st.sidebar.expander("About the agent"):
    st.markdown(
        """
    **Tools available:**
    - `clarify` — Ask user for missing info
    - `timeline` — Get tweets from an account
    - `social_search` — Search tweets by keyword
    - `lookup` — Web/news search
    - `fetch` — Read a URL
    - `format` — Render items as markdown digest
    - `send` — Send to Telegram (with confirmation)
    - `policy` — Search company policy
    - `papers` — Search arXiv papers
    - `paper_text` — Read arXiv PDF
    - `wikipedia` — Search Wikipedia (bonus)
    - `youtube_search` — Search YouTube (bonus)

    **Example queries:**
    - "Tweet mới nhất của Sam Altman"
    - "Tin tức AI hôm nay"
    - "Tìm paper về RAG evaluation"
    - "Black hole là gì?"
    - "Video YouTube về transformer"
    """
    )

st.sidebar.divider()
if st.sidebar.button("🗑️ Clear conversation"):
    st.session_state.messages = []

# ── Init session ──
if "messages" not in st.session_state:
    st.session_state.messages = []
if "tool_events" not in st.session_state:
    st.session_state.tool_events = []

# ── Chat UI ──
st.title("🩺 Research Agent Chat")
st.caption("Ask about tweets, news, papers, Wikipedia, YouTube, or company policy.")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "tool_calls_display" in msg:
            for tc in msg["tool_calls_display"]:
                st.code(f"🔧 {tc['name']}({json.dumps(tc['args'], ensure_ascii=False)})", language=None)
    if "tool_results_display" in msg:
        with st.expander("🔧 Tool results"):
            for tr in msg["tool_results_display"]:
                r = tr.get("result", {})
                err_text = r.get("error") or r.get("status") or ""
                if err_text:
                    st.warning(f"{tr['tool']}: {err_text}")
                else:
                    items = r.get("items", [])
                    st.write(f"**{tr['tool']}** — {len(items)} items")
                    for item in items[:3]:
                        title = item.get("title", "")
                        url = item.get("url", "")
                        summary = (item.get("summary") or "")[:200]
                        st.markdown(f"- [{title}]({url})" if url else f"- {title}")
                        if summary:
                            st.caption(summary)

if prompt := st.chat_input("Type your request..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    try:
        provider = make_provider(provider_name)
        tool_declarations = load_tool_declarations(ROOT / "artifacts" / "tools.yaml")
        openai_tools = to_openai_tools(tool_declarations)
        system_prompt = (ROOT / "artifacts" / "system_prompt.md").read_text(encoding="utf-8")
        model = model_override or None

        messages = [
            {"role": "system", "content": system_prompt},
            *st.session_state.messages,
        ]

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = provider.complete(
                    messages,
                    openai_tools,
                    model=model,
                    temperature=0.0,
                )
                text = response.text or ""
                calls = response.tool_calls

                from tools import TOOL_FUNCTIONS

                tool_calls_display = []
                tool_results_display = []
                for call in calls:
                    func = TOOL_FUNCTIONS.get(call.name)
                    result = None
                    if func:
                        try:
                            result = func(**call.args)
                        except Exception as exc:
                            result = {"error": type(exc).__name__, "message": str(exc)}
                    tool_calls_display.append({"name": call.name, "args": call.args, "tool": call.name})
                    tool_results_display.append({"tool": call.name, "args": call.args, "result": result})

                if text:
                    st.markdown(text)

                for tc in tool_calls_display:
                    st.code(f"🔧 {tc['name']}({json.dumps(tc['args'], ensure_ascii=False)})", language=None)

                if tool_results_display:
                    with st.expander("🔧 Tool results"):
                        for tr in tool_results_display:
                            r = tr.get("result", {})
                            err_text = r.get("error") or r.get("status") or ""
                            if err_text:
                                st.warning(f"{tr['tool']}: {err_text}")
                            else:
                                items = r.get("items", [])
                                markdown = r.get("markdown", "")
                                if markdown:
                                    st.markdown(markdown)
                                elif items:
                                    st.write(f"**{tr['tool']}** — {len(items)} items")
                                    for item in items[:3]:
                                        title = item.get("title", "")
                                        url = item.get("url", "")
                                        summary = (item.get("summary") or "")[:300]
                                        st.markdown(f"- [{title}]({url})" if url else f"- {title}")
                                        if summary:
                                            st.caption(summary)
                                else:
                                    st.write(f"**{tr['tool']}**: {json.dumps(r, ensure_ascii=False)[:500]}")

            reply = text or "I'll start researching that."
            msg_entry = {
                "role": "assistant",
                "content": reply,
                "tool_calls_display": tool_calls_display,
                "tool_results_display": tool_results_display,
            }
            st.session_state.messages.append(msg_entry)

    except Exception as exc:
        st.error(f"Error: {type(exc).__name__}: {exc}")
