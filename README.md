# 🤖 Suraya Research Team — Multi-Agent System

A multi-agent AI research system where **3 specialized agents collaborate** to research any topic and produce a polished report. Built with Python, FastAPI, and Claude AI.

---

## ✨ How It Works

```
You type a topic
      ↓
🔍 Scout    → Gathers raw information & facts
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
Edit `.env`:
```
ANTHROPIC_API_KEY=your_key_here
```

### 3. Run the server
```bash
python server.py
```

### 4. Open in browser
```
http://localhost:8000
```

---

## 🗂️ Project Structure

```
suraya-research-team/
├── server.py              # FastAPI backend + SSE streaming
├── agents/
│   ├── base.py            # Base agent with Claude streaming
│   ├── scout.py           # Scout — gathers information
│   ├── analyst.py         # Analyst — critiques & finds insights
│   └── writer.py          # Writer — final polished report
├── static/
│   └── index.html         # Web UI
├── requirements.txt
└── .env
```

---

## 🔑 API Key

Get your free Anthropic API key at 👉 [console.anthropic.com](https://console.anthropic.com)

---

## 🛣️ Roadmap

- [ ] Web search tool integration (real-time internet research)
- [ ] Export report as PDF
- [ ] Add more agents (Fact Checker, Summarizer)
- [ ] Connect to Suraya Voice Agent

---

*Built with ❤️ for Suraya AI*
