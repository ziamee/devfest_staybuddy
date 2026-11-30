# StayBuddy

A friendly hotel booking assistant for Cebu, built with Google's [Agent Development Kit (ADK)](https://google.github.io/adk-docs/) and Gemini during a DevFest workshop.

StayBuddy searches a small made-up hotel list, books rooms, and remembers each guest's preferences and past stays.

## Features

- **Search rooms** by area (Mactan, IT Park, Lahug) and budget. It never invents hotels or prices.
- **Book rooms** only after the guest confirms the hotel, room, check-in date and number of nights.
- **Remember preferences** (room type, budget, special requests) for each guest across chats.
- **Long-term memory**: every chat is saved to memory, and StayBuddy can recall earlier stays ("Where did I stay last time?").
- **Shared hotel policy** loaded into app state for every guest.
- **Event compaction** keeps long chats short by summarizing older turns.
- **Automatic retries** with backoff when Gemini returns `503 UNAVAILABLE` during demand spikes.

## Hotels (sample data)

| Hotel | Area | Rooms (₱ per night) |
|---|---|---|
| Tala Bay Resort | Mactan | Sea-view king 6,500 · Garden twin 4,800 |
| Kalye Uno Hotel | IT Park | Standard queen 3,200 · Deluxe twin 3,900 |
| Banwa Garden Inn | Lahug | Standard twin 2,500 · Family room 4,200 |

## Requirements

- Python 3.10 or newer
- A free Google AI Studio API key: https://aistudio.google.com/apikey

## Setup

```bash
git clone https://github.com/ziamee/devfest_staybuddy.git
cd devfest_staybuddy
bash setup.sh
```

`setup.sh` creates a virtual environment, installs the dependencies, and asks for your API key (saved to `.env`, which is git-ignored).

## Run

```bash
source venv/bin/activate
adk web --reload_agents
```

Open the URL it prints (usually http://localhost:8000) and pick **stay_buddy** from the agent dropdown.

### Try these messages

1. `I need a room in Mactan for 2 nights from December 12. My budget is 7000 pesos a night. I always want a non-smoking room with a sea view.`
2. `Book the sea-view king at Tala Bay Resort.`
3. Click **New Session**, then ask: `Where did I stay last time?`

## Project structure

```
devfest_staybuddy/
├── setup.sh            # one-time setup
├── requirements.txt    # pinned dependencies
└── stay_buddy/
    ├── __init__.py
    └── agent.py        # tools, callbacks, agent and app
```

## Changing the model

The model is set at the top of `stay_buddy/agent.py`:

```python
MODEL = "gemini-3.1-flash-lite"
```

If you keep getting `503 UNAVAILABLE` errors, the model is overloaded. Wait a minute or switch to another Gemini model your key can use.

## Notes

- Memory and sessions in `adk web` are stored locally. Long-term memory is in-memory only and is cleared when you restart the server.
- Never commit your `.env` file or share your API key.
