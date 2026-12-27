# Jarvis 2.0

A personal assistant: web interface, Python API, SQLite storage and Claude.

## Run on a laptop

Needs Python 3.9 or newer (python.org) and an API key from console.anthropic.com (usage is billed).
Download the code (green **Code** button, then **Download ZIP**), unzip it and open a terminal
in that folder.

Windows (PowerShell):

    $env:ANTHROPIC_API_KEY="your-key"
    python server/web.py

macOS or Linux:

    export ANTHROPIC_API_KEY="your-key"
    python3 server/web.py

Then open http://localhost:8000 and keep the terminal open. Press Ctrl+C to stop.

With Docker: copy `.env.example` to `.env`, fill it in, run `docker compose up --build`,
and enter your `JARVIS_TOKEN` when the page asks.

## What it does

- Chat, tasks, notes, facts and reminders
- Questions about your .txt, .md and .csv files
- Voice replies and a "Jarvis" wake word in browsers with speech recognition (the browser may
  send audio to its vendor's speech service)
- Home Assistant control (`HA_URL`, `HA_TOKEN`); deletes and device actions ask first

## Layout

- `web/`: browser interface
- `server/`: API (`web.py`), agent and tools (`jarvis.py`), tests
- `console/`: the claude.ai artifact version

## Limits

Single user. Chat history is held in memory and resets on restart. Reminders show only while
the page or command line is open. No calendar or email yet. Do not expose it to the internet
without HTTPS in front of it.

## Test

    cd server && python3 test_jarvis.py && python3 test_web.py
