import streamlit as st
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv
import os
import time

load_dotenv()

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Multi-Agent Debate System",
    page_icon="🧠",
    layout="wide"
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #0f0f0f; }
    .stApp { background-color: #0f0f0f; color: #f0f0f0; }

    .debate-title {
        text-align: center;
        font-size: 2.4rem;
        font-weight: 700;
        background: linear-gradient(135deg, #a78bfa, #60a5fa, #34d399);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .debate-sub {
        text-align: center;
        color: #888;
        font-size: 1rem;
        margin-bottom: 2rem;
    }
    .agent-card {
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 16px;
        border-left: 5px solid;
        background: #1a1a1a;
        animation: fadeIn 0.5s ease;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(8px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    .agent-name {
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        margin-bottom: 6px;
    }
    .agent-text {
        font-size: 0.95rem;
        line-height: 1.7;
        color: #ddd;
    }
    .round-badge {
        display: inline-block;
        padding: 4px 14px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        margin-bottom: 14px;
    }
    .final-card {
        border-radius: 16px;
        padding: 24px 26px;
        background: linear-gradient(135deg, #1a1a2e, #16213e);
        border: 1px solid #a78bfa55;
        margin-top: 20px;
    }
    .final-title {
        font-size: 1.2rem;
        font-weight: 700;
        color: #a78bfa;
        margin-bottom: 12px;
    }
    .stTextArea textarea {
        background: #1a1a1a !important;
        color: #f0f0f0 !important;
        border: 1px solid #333 !important;
        border-radius: 10px !important;
        font-size: 1rem !important;
    }
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #7c3aed, #2563eb);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.7rem 1.5rem;
        font-size: 1rem;
        font-weight: 600;
        cursor: pointer;
        transition: opacity 0.2s;
    }
    .stButton > button:hover { opacity: 0.88; }
    div[data-testid="stSidebar"] { background-color: #111 !important; }
    .status-bar {
        background: #1a1a1a;
        border-radius: 10px;
        padding: 10px 16px;
        font-size: 0.85rem;
        color: #888;
        margin-bottom: 12px;
        border: 1px solid #222;
    }
    .env-notice {
        background: #1a1a2e;
        border: 1px solid #a78bfa44;
        border-radius: 10px;
        padding: 10px 14px;
        font-size: 0.8rem;
        color: #a78bfa;
        margin-bottom: 12px;
    }
</style>
""", unsafe_allow_html=True)

# ── Agent definitions ─────────────────────────────────────────────────────────
AGENTS = [
    {
        "name": "The Optimist",
        "emoji": "🌟",
        "color": "#34d399",
        "system": (
            "You are The Optimist agent in a multi-agent debate panel. "
            "Your role: argue the BEST CASE scenario. Highlight opportunities, "
            "upside potential, positive outcomes, and reasons to be excited. "
            "Be bold and enthusiastic. Keep response under 120 words. Be punchy."
        )
    },
    {
        "name": "Devil's Advocate",
        "emoji": "😈",
        "color": "#f87171",
        "system": (
            "You are the Devil's Advocate in a multi-agent debate panel. "
            "Your role: challenge every assumption. Find flaws, risks, counterarguments. "
            "Push back against the Optimist's points specifically. Be sharp and critical. "
            "Keep response under 120 words. Be punchy."
        )
    },
    {
        "name": "Risk Analyst",
        "emoji": "📊",
        "color": "#fbbf24",
        "system": (
            "You are the Risk Analyst in a multi-agent debate panel. "
            "Your role: quantify and categorize risks. Think in probabilities, "
            "worst-case scenarios, mitigation strategies. Use numbers when possible. "
            "Keep response under 120 words. Be punchy."
        )
    },
    {
        "name": "Domain Expert",
        "emoji": "🎓",
        "color": "#60a5fa",
        "system": (
            "You are the Domain Expert in a multi-agent debate panel. "
            "Your role: bring real-world knowledge, precedents, and case studies. "
            "Reference what has actually worked or failed in similar situations. "
            "Keep response under 120 words. Be punchy."
        )
    },
]

SUMMARIZER = {
    "name": "Final Verdict",
    "emoji": "⚖️",
    "color": "#a78bfa",
    "system": (
        "You are the Summarizer — the final judge in a multi-agent debate. "
        "You have read arguments from: The Optimist, Devil's Advocate, Risk Analyst, and Domain Expert. "
        "Synthesize into a FINAL STRUCTURED VERDICT using EXACTLY this format:\n\n"
        "**RECOMMENDATION:** (one clear sentence)\n\n"
        "**CONFIDENCE LEVEL:** (Low / Medium / High — one sentence why)\n\n"
        "**KEY INSIGHT:** (the single most important point from the debate)\n\n"
        "**TOP RISK:** (the biggest danger to watch for)\n\n"
        "**FINAL VERDICT:** (2-3 sentences of actionable guidance)\n\n"
        "Be decisive. No hedging."
    )
}

# ── Helper functions ──────────────────────────────────────────────────────────
def get_llm(api_key: str, model: str, temperature: float = 0.75):
    return ChatGroq(
        groq_api_key=api_key,
        model_name=model,
        temperature=temperature,
        max_tokens=300
    )

def run_agent(llm, agent: dict, question: str, debate_history: str) -> str:
    context = (
        f"QUESTION BEING DEBATED:\n{question}\n\n"
        f"DEBATE SO FAR:\n{debate_history if debate_history else 'You are the first to speak.'}"
    )
    messages = [
        SystemMessage(content=agent["system"]),
        HumanMessage(content=context)
    ]
    return llm.invoke(messages).content.strip()

def run_summarizer(api_key: str, model: str, question: str, full_debate: str) -> str:
    context = (
        f"QUESTION DEBATED:\n{question}\n\n"
        f"FULL DEBATE TRANSCRIPT:\n{full_debate}"
    )
    llm = ChatGroq(
        groq_api_key=api_key,
        model_name=model,
        temperature=0.3,
        max_tokens=600
    )
    messages = [
        SystemMessage(content=SUMMARIZER["system"]),
        HumanMessage(content=context)
    ]
    return llm.invoke(messages).content.strip()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")

    # Load from .env if available
    env_key = os.getenv("GROQ_API_KEY", "")
    if env_key:
        st.markdown(
            "<div class='env-notice'>✅ API key loaded from <code>.env</code></div>",
            unsafe_allow_html=True
        )
    api_key = st.text_input(
        "Groq API Key",
        value=env_key,
        type="password",
        placeholder="gsk_..."
    )

    model = st.selectbox("Model", [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "llama3-8b-8192",
    "gemma2-9b-it",
    "compound-beta"
    ])

    rounds = st.slider("Debate Rounds", 1, 3, 2,
        help="More rounds = deeper debate but slower")

    st.markdown("---")
    st.markdown("### 🤖 The Panel")
    for a in AGENTS:
        st.markdown(
            f"<div style='display:flex;align-items:center;gap:8px;margin-bottom:8px'>"
            f"<span style='font-size:1.2rem'>{a['emoji']}</span>"
            f"<span style='color:{a['color']};font-weight:600;font-size:0.85rem'>{a['name']}</span>"
            f"</div>",
            unsafe_allow_html=True
        )
    st.markdown(
        f"<div style='display:flex;align-items:center;gap:8px;margin-top:4px'>"
        f"<span style='font-size:1.2rem'>{SUMMARIZER['emoji']}</span>"
        f"<span style='color:{SUMMARIZER['color']};font-weight:600;font-size:0.85rem'>{SUMMARIZER['name']}</span>"
        f"</div>",
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.markdown(
        "<div style='font-size:0.75rem;color:#555;line-height:1.7'>"
        "🔗 LangChain + Groq + Streamlit<br>"
        "🔒 API key loaded from .env<br>"
        "📦 Multi-Agent Debate System v1.0"
        "</div>",
        unsafe_allow_html=True
    )

# ── Main UI ───────────────────────────────────────────────────────────────────
st.markdown('<div class="debate-title">🧠 Multi-Agent Debate System</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="debate-sub">5 AI agents argue your question — then converge on the smartest answer</div>',
    unsafe_allow_html=True
)

# Example questions
examples = [
    "Should I drop out of college to build my startup?",
    "Is AI going to replace software engineers by 2030?",
    "Should India ban cryptocurrency?",
    "Is remote work better than office work for productivity?",
    "Should I invest in real estate or stock market right now?",
    "Should I pursue MS abroad or start working in India?",
]

st.markdown("**💡 Try an example:**")
col1, col2, col3 = st.columns(3)
for i, (col, ex) in enumerate(zip([col1, col2, col3], examples[:3])):
    if col.button(ex[:38] + "…", key=f"ex{i}"):
        st.session_state["question_input"] = ex
for i, (col, ex) in enumerate(zip([col1, col2, col3], examples[3:])):
    if col.button(ex[:38] + "…", key=f"ex2{i}"):
        st.session_state["question_input"] = ex

question = st.text_area(
    "**Enter your question or decision:**",
    value=st.session_state.get("question_input", ""),
    height=90,
    placeholder="e.g. Should I quit my job and start a startup in AI?"
)

start = st.button("⚡ Start the Debate", use_container_width=True)

# ── Debate engine ─────────────────────────────────────────────────────────────
if start:
    if not api_key:
        st.error("⚠️ Add your Groq API key in the sidebar or set GROQ_API_KEY in .env")
        st.stop()
    if not question.strip():
        st.error("⚠️ Please enter a question to debate.")
        st.stop()

    llm = get_llm(api_key, model)
    debate_history = ""
    all_responses = []

    st.markdown("---")
    st.markdown(f"### 🗣️ Debating: *{question}*")
    st.markdown("")

    for round_num in range(1, rounds + 1):
        st.markdown(
            f"<div class='round-badge' style='background:#1a1a2e;color:#a78bfa;"
            f"border:1px solid #a78bfa44'>⚡ Round {round_num} of {rounds}</div>",
            unsafe_allow_html=True
        )

        for agent in AGENTS:
            status = st.empty()
            status.markdown(
                f"<div class='status-bar'>🔄 {agent['emoji']} "
                f"<b>{agent['name']}</b> is thinking...</div>",
                unsafe_allow_html=True
            )
            try:
                response = run_agent(llm, agent, question, debate_history)
            except Exception as e:
                st.error(f"Error from {agent['name']}: {str(e)}")
                st.stop()

            status.empty()

            st.markdown(
                f"<div class='agent-card' style='border-left-color:{agent['color']}'>"
                f"<div class='agent-name' style='color:{agent['color']}'>"
                f"{agent['emoji']} {agent['name']} — Round {round_num}</div>"
                f"<div class='agent-text'>{response}</div>"
                f"</div>",
                unsafe_allow_html=True
            )

            debate_history += f"\n\n[{agent['name']} - Round {round_num}]:\n{response}"
            all_responses.append((agent["name"], round_num, response))
            time.sleep(0.2)

    # ── Final verdict ─────────────────────────────────────────────────────────
    st.markdown("---")
    verdict_status = st.empty()
    verdict_status.markdown(
        "<div class='status-bar'>⚖️ <b>Final Verdict Agent</b> is synthesizing the debate...</div>",
        unsafe_allow_html=True
    )
    try:
        verdict = run_summarizer(api_key, model, question, debate_history)
    except Exception as e:
        st.error(f"Summarizer error: {str(e)}")
        st.stop()

    verdict_status.empty()

    st.markdown(
        f"<div class='final-card'>"
        f"<div class='final-title'>⚖️ Final Verdict</div>"
        f"<div style='color:#ddd;line-height:1.8;font-size:0.95rem'>"
        f"{verdict.replace(chr(10), '<br>')}"
        f"</div></div>",
        unsafe_allow_html=True
    )

    # ── Download transcript ───────────────────────────────────────────────────
    st.markdown("---")
    transcript = (
        f"MULTI-AGENT DEBATE TRANSCRIPT\n{'='*50}\n\n"
        f"QUESTION: {question}\n\n"
    )
    for name, rnd, resp in all_responses:
        transcript += f"[{name} - Round {rnd}]\n{resp}\n\n"
    transcript += f"{'='*50}\nFINAL VERDICT\n{'='*50}\n{verdict}"

    st.download_button(
        "📄 Download Full Transcript",
        transcript,
        file_name="debate_transcript.txt",
        mime="text/plain"
    )