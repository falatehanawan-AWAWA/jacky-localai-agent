# Jacky – Local AI Assistant (Prototype)

An offline AI assistant that runs a local LLM on your own machine. Built as a learning project during my Master's in Computer Science at BINUS University.

## Features
- **Local LLM via Ollama** (Qwen2.5 7B): no cloud API, no data leaves the machine
- **Persistent memory in SQLite**: chat history survives restarts, and the most recent messages are sent back to the model as context
- **Configurable personality**: `personality.json` plus a small state engine (`state_engine.py`) build the system prompt dynamically
- **Anti-hallucination rules** in the system prompt, with temperature 0 for consistent answers
- **Desktop chat UI** in Tkinter; requests run on a background thread so the UI stays responsive

## Project structure
```
gui_app.py        # Tkinter app and Ollama chat loop
database.py       # SQLite memory: save, load recent, clear
state_engine.py   # Personality profile and dynamic system prompt
personality.json  # Editable personality profile
```

## How to run
1. Install [Ollama](https://ollama.com) and pull the model:
   ```
   ollama pull qwen2.5:7b
   ```
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Start the app (with Ollama running):
   ```
   python gui_app.py
   ```
   Create the model before running:
```
ollama pull phi3
ollama create jacky -f Modelfile
```

## Status and known limitations
This is a prototype.
- Memory is a simple "last N messages" window; there is no summarization or semantic search yet
- The state engine is rule-based (e.g. curiosity rises when the user asks questions); it does not yet change the model's behavior much
- Responses can be slow on CPU-only machines with a 7B model

## Roadmap
- [ ] Retrieval-augmented generation (RAG) over local documents in `knowledge_base/`
- [ ] Expose tools to the model (e.g. via an MCP server)
- [ ] Package with Docker for one-command setup

English system prompt, jacky Modelfile, longer timeout
