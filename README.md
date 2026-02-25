# 🎨 MCP Paint Agent

An autonomous AI agent that controls Microsoft Paint using:

- Google Gemini (function calling)
- MCP-style TCP server
- Windows GUI automation (pywinauto + win32)
- JSON-RPC protocol

## 🧠 Example Prompt

> "Open Paint and draw a blue rectangle with 'Agentic AI' written inside."

The agent autonomously:
1. Calls `open_paint`
2. Calls `draw_rectangle`
3. Calls `add_text`

## 🛠 Setup

1. Create a `.env` file:
GEMINI_API_KEY=your_key_here

2. Install dependencies:

3. Run server:
python paint_server_tcp.py


4. Run agent:
python agent_client.py

## ⚠️ Requirements

- Windows OS
- Display scaling must be 100%
- Classic Microsoft Paint

---

Built as part of an Agentic AI assignment.
