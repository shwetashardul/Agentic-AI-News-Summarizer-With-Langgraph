# 🤖 LangGraph Agentic AI Platform

A modular, production-ready **Agentic AI** platform built with **LangGraph** and **Streamlit**, showcasing multiple intelligent use cases — from conversational chatbots to autonomous AI news summarization pipelines. Designed to demonstrate real-world agentic architecture, **prompt chaining**, **Chain of Thought (CoT) prompting**, stateful graph execution, and tool-augmented reasoning.

---

## 🧠 What Makes This "Agentic"?

Unlike traditional LLM wrappers that call a model once and return a result, this platform uses **agentic principles**:

| Principle | How It's Applied |
|---|---|
| **Autonomy** | Agents decide tool use via conditional edges — no hardcoded flow |
| **Multi-step reasoning** | Graphs chain multiple nodes (fetch → summarize → save) |
| **Tool use** | LLM dynamically calls Tavily search when it needs external information |
| **State persistence** | Shared `State` object flows through every node in the graph |
| **Self-routing** | `tools_condition` lets the LLM decide when to invoke tools vs. respond |

---

## 🏗️ Agentic Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Streamlit UI Layer                     │
│   Sidebar (LLM config, use case, API keys) + Chat display   │
└────────────────────────┬────────────────────────────────────┘
                         │ user_controls
┌────────────────────────▼────────────────────────────────────┐
│                     Main Orchestrator                        │
│          main.py → LLM init → GraphBuilder → invoke         │
└────────────────────────┬────────────────────────────────────┘
                         │
          ┌──────────────┼──────────────┐
          │              │              │
┌─────────▼──────┐ ┌─────▼──────┐ ┌───▼──────────────┐
│ Basic Chatbot  │ │Chatbot+Web │ │   AI News Agent  │
│                │ │            │ │                  │
│  START         │ │  START     │ │  fetch_news      │
│    │           │ │    │       │ │      │           │
│  chatbot       │ │  chatbot   │ │  summarize_news  │
│    │           │ │  ╱    ╲    │ │      │           │
│   END          │ │tools  END  │ │  save_result     │
│                │ │  ╲    ╱    │ │      │           │
│                │ │  chatbot   │ │     END          │
└────────────────┘ └────────────┘ └──────────────────┘
  Linear Graph      ReAct Loop       Pipeline Graph
```

### Architecture Type: **Multi-Pattern Agentic Graph**

This platform implements **three distinct agentic patterns** within a single codebase:

1. **Linear Graph** (Basic Chatbot) — single-node, direct `START → chatbot → END`
2. **ReAct Loop** (Chatbot With Web) — cyclic graph with conditional tool routing; the LLM autonomously decides when to call tools
3. **Sequential Pipeline** (AI News) — multi-node deterministic pipeline with prompt chaining across nodes

---

## 🔗 Prompt Chaining Technique

The **AI News** use case demonstrates **explicit prompt chaining** — each node performs one focused task and passes enriched state to the next:

```
User Input (timeframe: daily / weekly / monthly)
       │
       ▼
┌─────────────────────────────────────────┐
│  Node 1: fetch_news                     │
│  → Tavily API: searches top AI news     │
│  → Filters by time range                │
│  → Adds news_data[] to shared state     │
└─────────────────┬───────────────────────┘
                  │  state['news_data']
                  ▼
┌─────────────────────────────────────────┐
│  Node 2: summarize_news                 │
│  Prompt: "Summarize AI news into        │
│   markdown. Date in YYYY-MM-DD IST,     │
│   concise summary, Source URL as link,  │
│   sorted latest first."                 │
│  → LLM produces structured markdown    │
│  → Adds summary to shared state         │
└─────────────────┬───────────────────────┘
                  │  state['summary']
                  ▼
┌─────────────────────────────────────────┐
│  Node 3: save_result                    │
│  → Writes markdown to ./AINews/         │
│  → {frequency}_summary.md              │
└─────────────────────────────────────────┘
```

Each node has a **single responsibility** — enabling independent testing, debugging, and swapping of individual pipeline stages without touching the rest.

---

## 🧩 Chain of Thought (CoT) Prompting

The `summarize_news` node uses **Chain of Thought prompting** to guide the LLM through structured reasoning before producing output. Instead of asking directly for a summary, the prompt breaks the task into explicit mental steps:

```
Step 1 — Identify the core event:
         What is the main thing that happened or was announced?

Step 2 — Assess significance:
         Why does this matter to the AI industry or society?

Step 3 — Convert the date to IST (GMT+5:30) in YYYY-MM-DD format.

Step 4 — Write a single concise sentence combining the event and its significance.

→ Output ONLY the final markdown. No reasoning, no explanations.
```

### Why CoT here?

| Without CoT | With CoT |
|---|---|
| Model jumps straight to output | Model reasons through each article before writing |
| Dates may be wrong timezone | Explicit IST conversion step reduces errors |
| Summaries miss the "so what" | Significance step forces relevance in every summary |
| Model may leak thinking to UI | Explicit "output ONLY markdown" instruction suppresses it |

This is a **Zero-Shot CoT** pattern — no examples are provided; the model is guided purely by structured reasoning instructions in the system prompt.

---

## 📁 Project Structure

```
AINewsSummarizer/
├── app.py                              # Entry point
├── requirements.txt
├── AINews/                             # Auto-generated news summaries (output)
│   ├── daily_summary.md
│   ├── weekly_summary.md
│   └── monthly_summary.md
└── src/langgraphagenticai/
    ├── main.py                         # Orchestrator: wires UI → LLM → Graph → Display
    ├── state/
    │   └── state.py                    # Shared State (TypedDict with message accumulation)
    ├── graph/
    │   └── graph_builder.py            # Builds use-case-specific LangGraph graphs
    ├── nodes/                          # Agent node implementations (one class per concern)
    │   ├── basic_chatbot_node.py
    │   ├── chatbot_with_Tool_node.py
    │   └── ai_news_node.py
    ├── tools/
    │   └── search_tool.py              # Tavily web search tool definition
    ├── LLMS/
    │   └── groqllm.py                  # LLM factory (Groq)
    └── ui/
        ├── uiconfigfile.ini            # Centralized UI config (models, use cases)
        ├── uiconfigfile.py             # Config parser
        └── streamlitui/
            ├── loadui.py               # Sidebar rendering + user input collection
            └── display_result.py       # Use-case-aware result rendering
```

### Modularity Highlights

- **Adding a new use case** requires only: a new node class in `nodes/`, a new graph method in `graph_builder.py`, the name added to `uiconfigfile.ini`, and a display branch in `display_result.py` — nothing else changes.
- **Swapping the LLM** only touches `groqllm.py` — all nodes receive the model via dependency injection.
- **UI is config-driven**: model names and use case options live in `uiconfigfile.ini`, not hardcoded in Python.

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Agentic Framework | [LangGraph](https://github.com/langchain-ai/langgraph) |
| LLM Provider | [Groq](https://console.groq.com) (`qwen/qwen3-32b`, `llama-3.1-8b-instant`) |
| Web Search & News | [Tavily](https://app.tavily.com) |
| LLM Abstraction | LangChain + `langchain-groq` |
| UI | Streamlit |
| State Management | LangGraph `StateGraph` + `TypedDict` |

---

## 🚀 Use Cases

### 1. Basic Chatbot
A minimal single-node LangGraph chatbot. Demonstrates the base graph pattern: state in → LLM invoke → state out.

**Graph:** `START → chatbot → END`

### 2. Chatbot With Web (ReAct Agent)
An autonomous agent with **live web search** via Tavily. The LLM decides — using `tools_condition` — whether to answer from its training knowledge or fetch real-time web results first. Implements the classic **ReAct (Reason + Act)** loop as a cyclic graph.

**Graph:** `START → chatbot ⇄ tools → END`

### 3. AI News Summarizer (Pipeline Agent)
A fully autonomous **multi-node pipeline** that:
- Fetches the latest global AI news via Tavily (daily / weekly / monthly scope)
- Summarizes and formats articles using LLM prompt chaining
- Saves a structured markdown report to `./AINews/`
- Renders the output directly in the Streamlit UI

No human-in-the-loop after clicking "Fetch" — the agent runs the complete pipeline autonomously.

**Graph:** `fetch_news → summarize_news → save_result → END`

---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.10+
- [Groq API Key](https://console.groq.com/keys)
- [Tavily API Key](https://app.tavily.com/home) *(required for Chatbot With Web and AI News)*

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd AINewsSummarizer

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# Install dependencies
pip install -r requirements.txt
```

### Run

```bash
streamlit run app.py
```

---

## 🖥️ Usage

1. Open the app in your browser (default: `http://localhost:8501`)
2. In the **sidebar**, select your LLM and model
3. Enter your **Groq API Key**
4. Select a **Use Case**:
   - *Basic Chatbot* — type a message and chat
   - *Chatbot With Web* — enter Tavily API key, ask anything with live web access
   - *AI News* — enter Tavily API key, select a time frame, click **Fetch Latest AI News**
5. Generated news summaries are saved to `./AINews/` for offline reference

---

## 🔑 Key Agentic Concepts Demonstrated

| Concept | Where |
|---|---|
| Stateful graph with shared state | `state/state.py`, `graph/graph_builder.py` |
| Prompt chaining (3-node pipeline) | `nodes/ai_news_node.py` |
| Chain of Thought (Zero-Shot CoT) | `nodes/ai_news_node.py` → `summarize_news()` |
| ReAct tool-use loop | `graph_builder.chatbot_with_tools_build_graph()` |
| Conditional routing | `tools_condition` (LangGraph prebuilt) |
| Dependency injection | LLM passed into every node via constructor |
| Single-responsibility nodes | Each node class does exactly one task |
| Config-driven UI | `ui/uiconfigfile.ini` drives all dropdowns |

---

## 📄 License

MIT License — feel free to use, modify, and build on this project.
