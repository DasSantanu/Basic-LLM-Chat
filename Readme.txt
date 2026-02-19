# 🤖 Basic LLM Chat

A clean, self-contained LLM chat app powered by **Anthropic Claude**. Pure Python backend (no frameworks) + a polished browser UI with markdown rendering, code highlighting, and conversation history.

---

## ⚡ Setup in VS Code

### 1. Open the project
```
File → Open Folder → select basic_llm/
```

### 2. Create a virtual environment
Open the terminal (`Ctrl+\``) and run:

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Add your API key
Copy `.env.example` to `.env` and paste your key:
```bash
cp .env.example .env
```
Then edit `.env`:
```
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```
Get your key at → https://console.anthropic.com/

### 5. Run the server
```bash
python server.py
```
Open **http://localhost:5000** in your browser. 🎉

---

## ✨ Features

| Feature | Details |
|---|---|
| **Chat UI** | Clean dark terminal-style interface |
| **Markdown** | Bold, italic, code blocks, lists rendered live |
| **Code copy** | One-click copy button on every code block |
| **Multi-turn** | Full conversation history sent each turn |
| **New Chat** | Reset button clears history server-side |
| **Suggestions** | Starter prompts on the empty state |

---

## 🗂 Project Structure

```
basic_llm/
├── server.py         # Python HTTP server + Anthropic API logic
├── index.html        # Chat UI (served by the Python server)
├── requirements.txt  # anthropic SDK
├── .env.example      # API key template
├── .env              # Your actual key (never commit this!)
└── README.md
```

---

## ⚙️ Configuration

Edit these constants at the top of `server.py`:

```python
MODEL      = "claude-3-5-haiku-20241022"  # swap to claude-opus-4 etc.
MAX_TOKENS = 1024                         # max response length
PORT       = 5000

SYSTEM_PROMPT = "..."                     # customize the AI's persona
```

### Available models
| Model | Speed | Cost |
|---|---|---|
| `claude-3-5-haiku-20241022` | ⚡ Fastest | $ Cheapest |
| `claude-3-5-sonnet-20241022` | Fast | $$ |
| `claude-opus-4-20250514` | Powerful | $$$ |

---

## 🔌 API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/` | Serves the chat UI |
| POST | `/api/chat` | Send a message, get a reply |
| POST | `/api/reset` | Clear conversation history |

### Example API call
```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!", "session_id": "my-session"}'
```

Response:
```json
{
  "reply": "Hello! How can I help you today?",
  "session_id": "my-session",
  "turn": 1
}
```