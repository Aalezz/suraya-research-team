# 🤖 Surayai Research Team — Multi-Agent System

A multi-agent AI research system where **3 specialized agents collaborate** to research any topic and produce a polished report. Built with Python, FastAPI, and Claude AI.

---

## ✨ How It Works

```
You type a topic
      ↓
🔍 Scout    → Searches the web and lists its sources
      ↓
🧠 Analyst  → Critiques findings & extracts insights  
      ↓
✍️ Writer   → Synthesizes everything into a final report
```

All agents stream their responses **in real-time** in the browser.

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Add your API key
```bash
cp .env.example .env   # then add your ANTHROPIC_API_KEY
```
Web search is billed by Anthropic on top of tokens. Scout runs at most five searches per topic.

### 3. Run the server
```bash
python server.py
```

### 4. Open in browser
```
http://localhost:8000
```

### Or run it free, without an API key

- **In Colab:** [open the notebook](https://colab.research.google.com/github/Aalezz/suraya-research-team/blob/main/colab.ipynb) and choose Run all.
- **On your computer:** install [Ollama](https://ollama.com/download), run `ollama pull gemma3:12b`, and use the four lines marked in `.env.example`.

In this mode Scout reads the best matching Wikipedia articles instead of searching the whole web, and a smaller model writes the report, so expect less depth.

---

## 🗂️ Project Structure

```
suraya-research-team/
├── server.py              # FastAPI backend + SSE streaming
├── agents/
│   ├── base.py            # Base agent with Claude streaming
│   ├── scout.py           # Scout — gathers information
│   ├── wikipedia.py       # Free search for running without an API key
│   ├── analyst.py         # Analyst — critiques & finds insights
│   └── writer.py          # Writer — final polished report
├── static/
│   └── index.html         # Web UI
├── requirements.txt
├── tests/                 # Run without an API key
└── .env.example
```

---

## 🔑 API Key

Get an Anthropic API key at 👉 [console.anthropic.com](https://console.anthropic.com). The free mode above does not need one.

---

## 🧪 Tests

```bash
pip install pytest && pytest
```

---

## 🛣️ Roadmap

- [ ] Export report as PDF
- [ ] Add more agents (Fact Checker, Summarizer)
- [ ] Connect to Suraya Voice Agent

---

*Built with ❤️ for Suraya AI*
