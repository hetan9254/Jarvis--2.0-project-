# Jarvis 2.0 server starter

Needs Python 3.9+ and an Anthropic API key (billed separately from the Claude app).

    export ANTHROPIC_API_KEY=...
    python3 jarvis.py

- Put .txt, .md or .csv files in `knowledge/` to ask about them.
- Set `HA_URL` and `HA_TOKEN` for Home Assistant. Deletes and device actions ask first.
- Reminders print the next time you press Enter after they are due.
- Check: `python3 test_jarvis.py` (uses a fake model).

Not included yet: voice, wake word, calendar, email, web gateway.
