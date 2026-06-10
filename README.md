# 🧠 Multi-Agent Debate System

> *"Why ask one AI when five arguing AIs produce a better answer?"*

A futuristic AI-powered decision-making tool where **5 specialized agents debate your question**, challenge each other's reasoning across multiple rounds, and converge into a single structured verdict — built with LangChain, Groq, and Streamlit.

---

## ✨ What It Does

Most AI tools give you one answer from one perspective. This system deploys a **panel of 5 AI agents**, each with a distinct role and worldview. They read each other's responses, challenge assumptions, and argue across multiple rounds — just like a real expert panel would.

| Agent | Role | What It Does |
|---|---|---|
| 🌟 The Optimist | Best-case thinker | Argues upside, opportunities, reasons to go for it |
| 😈 Devil's Advocate | Challenger | Attacks assumptions, finds flaws, pushes back hard |
| 📊 Risk Analyst | Quantitative thinker | Assigns probabilities, identifies worst-case scenarios |
| 🎓 Domain Expert | Knowledge base | Brings real-world precedents and case studies |
| ⚖️ Final Verdict | Synthesizer | Reads the full debate and delivers a structured decision |

---

## 🖥️ Demo

Ask it anything:

- *"Should I drop out of college to build my startup?"*
- *"Is AI going to replace software engineers by 2030?"*
- *"Should India ban cryptocurrency?"*
- *"Should I invest in real estate or stock market right now?"*

Watch 4 agents debate across 1–3 rounds in real time, then get a final verdict with **Recommendation → Confidence Level → Key Insight → Top Risk → Final Verdict**.

---

## 🚀 Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/yourusername/multi-agent-debate.git
cd multi-agent-debate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up your API key

Create a `.env` file in the root folder:

```env
GROQ_API_KEY=gsk_your_key_here
```

Get a **free** Groq API key at → [console.groq.com](https://console.groq.com)

### 4. Run the app

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser. That's it.

---

## 📁 Project Structure

```
multi-agent-debate/
├── app.py                 # Main Streamlit app + all agent logic
├── .env                   # Your Groq API key (never committed)
├── .gitignore             # Ignores .env, __pycache__, venv, etc.
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| [LangChain](https://langchain.com) | Agent orchestration and LLM messaging |
| [Groq API](https://groq.com) | Ultra-fast LLM inference (free tier available) |
| [Streamlit](https://streamlit.io) | Web UI — no frontend code needed |
| [python-dotenv](https://pypi.org/project/python-dotenv/) | Loads `.env` API keys securely |

---

## ⚙️ Configuration

All settings are available in the sidebar:

| Setting | Options | Default |
|---|---|---|
| Groq API Key | Your key or loaded from `.env` | From `.env` |
| Model | `llama3-70b-8192`, `llama3-8b-8192`, `mixtral-8x7b-32768`, `gemma2-9b-it` | `llama3-70b-8192` |
| Debate Rounds | 1 – 3 | 2 |

> **Tip:** More rounds = deeper, richer debate but takes longer. Start with 2 rounds.

---

## 🧠 How It Works

```
User Question
      │
      ▼
 Round 1 starts
      │
      ├─► 🌟 Optimist reads question → responds
      ├─► 😈 Devil's Advocate reads question + Optimist → challenges
      ├─► 📊 Risk Analyst reads all above → adds risk framing
      └─► 🎓 Domain Expert reads all above → adds real-world context
      │
 Round 2 (if selected) — each agent reads the full Round 1 and responds again
      │
      ▼
 ⚖️ Summarizer reads the ENTIRE debate transcript
      │
      ▼
 Structured Final Verdict:
   RECOMMENDATION / CONFIDENCE / KEY INSIGHT / TOP RISK / FINAL VERDICT
      │
      ▼
 📄 Download transcript as .txt
```

Each agent's response feeds into the next — so the debate **actually evolves** across rounds rather than repeating itself.

---

## 📦 Requirements

```
langchain
langchain-groq
streamlit
python-dotenv
```

Install all at once:

```bash
pip install -r requirements.txt
```

---

## 🔒 Security

- Your API key is stored in `.env` and **never hardcoded** in source files
- `.gitignore` ensures `.env` is never accidentally pushed to GitHub
- The sidebar also accepts a manually entered key (overrides `.env`)

---

## 🎓 Internship Project Notes

This project demonstrates:

- **Multi-agent architecture** — multiple LLM instances with distinct system prompts running in an orchestrated pipeline
- **Prompt engineering** — each agent has a carefully crafted persona that shapes its reasoning style
- **LangChain integration** — using `ChatGroq`, `HumanMessage`, and `SystemMessage` for structured agent communication
- **State management** — debate history is passed as context to each subsequent agent, enabling genuine cross-agent reasoning
- **Real-world applicability** — can be applied to business decisions, policy analysis, research questions, and personal dilemmas

### Possible Extensions

- Add a **5th debater** with a custom persona defined by the user
- **Export to PDF** instead of plain text
- **Memory across sessions** — agents remember previous debates
- **Domain-specific agents** — e.g. a Legal Agent, Financial Agent, or Medical Agent
- **Voice mode** — agents speak their arguments using text-to-speech
- **Scoring system** — users vote on which agent made the best argument

---

## 🤝 Contributing

Pull requests are welcome. For major changes, open an issue first to discuss what you'd like to change.

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 👤 Author



> *Inspired by the idea that the best decisions come not from one expert — but from a room full of experts who disagree with each other.*