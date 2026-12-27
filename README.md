# Jarvis 2.0

A personal assistant you run yourself: web interface, Python API, SQLite storage and Claude.
The Python code uses the standard library only, so there are no packages to install.

## Features

- Chat that can save, list and delete tasks, notes, facts and reminders
- Questions about your `.txt`, `.md` and `.csv` files
- Spoken replies and a "Jarvis" wake word in browsers that support them
- Home Assistant device control
- Approval prompt before the assistant deletes an item or controls a device

## Run on a laptop

Needs Python 3.9 or newer and an API key from [console.anthropic.com](https://console.anthropic.com/)
(usage is billed). Download the code (green **Code** button, then **Download ZIP**), unzip it and
open a terminal in that folder.

Windows (PowerShell):

    $env:ANTHROPIC_API_KEY="your-key"
    python server/web.py

macOS or Linux:

    export ANTHROPIC_API_KEY="your-key"
    python3 server/web.py

Then open http://localhost:8000 and keep the terminal open. Press Ctrl+C to stop.

For the terminal-only version, run `python3 server/jarvis.py`.

## Run with Docker

1. Copy `.env.example` to `.env`.
2. Set `ANTHROPIC_API_KEY`, and set `JARVIS_TOKEN` to a long random string.
3. Run `docker compose up --build`.
4. Open http://localhost:8000 and enter your token when the page asks.

## Settings

Set these as environment variables. `.env` is read by Docker Compose only.

| Name | Purpose | Default |
|---|---|---|
| `ANTHROPIC_API_KEY` | Claude API key | required |
| `JARVIS_TOKEN` | Access token for the web API | none |
| `JARVIS_MODEL` | Claude model (not passed through by Compose) | `claude-sonnet-5-6` |
| `JARVIS_HOST` | Address to listen on | `127.0.0.1` |
| `JARVIS_PORT` | Port | `8000` |
| `JARVIS_DB` | Database file | `jarvis.db` |
| `JARVIS_FILES` | Folder for your files | `knowledge` |
| `HA_URL`, `HA_TOKEN` | Home Assistant | none |

## Try saying

- "Add a task: call the bank"
- "Remind me at 6 pm to submit the report"
- "Remember that I prefer short answers"
- "What do my files say about the budget?"
- "Turn on the bedroom light" (needs Home Assistant and the device's entity ID)

For the wake word, press **Wake word**, then start your request with "Jarvis".

## Layout

- `web/`: browser interface
- `server/`: API (`web.py`), agent and tools (`jarvis.py`), tests
- `console/`: the claude.ai artifact version

## Privacy and limits

- Messages, and any saved items or file text the assistant reads, are sent to Anthropic.
- Browser speech recognition may send audio to the browser vendor.
- Never commit `.env`.
- Single user. Chat history is held in memory and resets on restart.
- Reminders show only while the page or command line is open.
- No calendar or email yet.
- Do not expose it to the internet without HTTPS in front of it.

## Test

    cd server && python3 test_jarvis.py && python3 test_web.py
