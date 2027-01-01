# Sleeper AGM Bot

A Streamlit web app that helps Dynasty fantasy football managers analyze their teams and make smarter decisions using AI-powered insights.

## Features

- **Team Roster Analysis** — View your starters and bench with dynasty rankings and estimated trade values
- **AI Team Analysis** — Get a full breakdown of your roster's strengths, weaknesses, and recommended actions
- **Waiver Wire Recommendations** — AI compares your roster with the top 30 free agents that fit your league's lineup slots and suggests 10 pickups
- **Dynasty Rankings** — Pulled live from FantasyPros
- **Rookie Tracking** — See which available players are rookies
- **League Info Dashboard** — View scoring settings and league configuration

## Requirements

- Python 3.9+
- A [Sleeper](https://sleeper.com) account
- A free [Google Gemini API key](https://aistudio.google.com/apikey)

## Setup

1. **Clone the repo**
   ```bash
   git clone https://github.com/jamesonphilip/SleeperAGMBot.git
   cd SleeperAGMBot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set your Gemini API key**
   ```bash
   cp .env.example .env
   # Edit .env and add your key, then load it into your shell
   set -a; source .env; set +a
   ```
   The app reads the key from the environment and does not open `.env` by itself, so load it in each new terminal. On Windows, set `GEMINI_API_KEY` as an environment variable instead.

4. **Run the app**
   ```bash
   streamlit run app.py
   ```

## Usage

1. Enter your Sleeper username and the current NFL season year
2. Select your league from the dropdown
3. Browse your roster with dynasty rankings and trade values
4. Click **Run Full Team Analysis** for an AI-powered team assessment
5. Click **Analyze Waiver Wire** for personalized free agent recommendations

## Configuration

| Variable | Required | What it does |
|----------|----------|--------------|
| `GEMINI_API_KEY` | For AI analysis | Your key from [aistudio.google.com/apikey](https://aistudio.google.com/apikey). The rest of the app works without it. |
| `GEMINI_MODEL` | No | Gemini model to use. Defaults to `gemini-3.6-flash`. |

Google retires Gemini models over time. If the app says that a model is no longer offered, pick a current one from Google's [model list](https://ai.google.dev/gemini-api/docs/models) and set `GEMINI_MODEL`. Retirement dates are on the [deprecations page](https://ai.google.dev/gemini-api/docs/deprecations).

## Notes

- **Sleeper's API is read-only.** This app analyzes and recommends — you execute moves manually in Sleeper.
- Dynasty rankings and rookie lists are scraped live from FantasyPros. If their site is unreachable, rankings will be unavailable but the rest of the app still works.
- Waiver suggestions leave out retired players and positions your league can't start. Unsigned players count only if they have a dynasty rank or are rookies. Players without a dynasty rank are ordered by Sleeper's own ranking.
- Gemini 3.6 Flash is used for AI analysis. It has a free tier, and your own request limits are shown in Google AI Studio.
- The app waits up to two minutes for an analysis before it reports an error.

## Project Layout

- `app.py` — Streamlit UI, Sleeper API calls and FantasyPros scraping
- `gemini.py` — Gemini request, model choice and error messages
- `waiver.py` — Picks and orders the free agents sent to the AI
- `tests/` — Tests for `gemini.py` and `waiver.py`; they make no network calls

Run the tests with:

```bash
python -m unittest discover -s tests
```

## Tech Stack

- [Streamlit](https://streamlit.io) — UI framework
- [Sleeper API](https://docs.sleeper.com) — Fantasy football data
- [FantasyPros](https://www.fantasypros.com) — Dynasty rankings (scraped)
- [Google Gemini 3.6 Flash](https://ai.google.dev/gemini-api/docs/models/gemini-3.6-flash) — AI analysis
- [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/) — HTML parsing
