# Weather API

A small [FastAPI](https://fastapi.tiangolo.com/) web service that looks up a
city's coordinates (via the [Nominatim](https://nominatim.org/) geocoding API)
and then fetches the current weather for those coordinates from the
[OpenWeather API](https://openweathermap.org/api). It exposes a single
endpoint, `GET /weather/{city}`, which returns the city, coordinates,
temperature (in Fahrenheit), and conditions as JSON.

> **Known issue (as of 2026-07-02):** the API key currently in `.env` is
> returning a `401 Unauthorized` error from OpenWeather. This can happen
> with newly created keys, which sometimes take a while to activate. We're
> waiting ~24 hours to see if it resolves on its own before investigating
> further (e.g. checking account email verification or plan subscription
> status). See the Troubleshooting section below for more detail.

## Project structure

```
weather-api/
├── weather.py         # The FastAPI app (defines the /weather/{city} endpoint)
├── requirements.txt   # Python packages this project depends on
├── .env               # Your real API key lives here (NOT committed to git)
├── .env.example        # A template showing what .env should contain
├── .gitignore          # Tells git to ignore .env, venv/, etc.
└── README.md            # This file
```

## Prerequisites

- Python 3.8+ installed
- An OpenWeather API key (free): sign up at
  [openweathermap.org/api](https://openweathermap.org/api) and copy the key
  from your account dashboard.
  - **Note:** a newly created key can take anywhere from a few minutes to a
    couple of hours to activate. If you get a `401 Unauthorized` error right
    after signing up, wait a bit and try again.

## Setup

### 1. Create and activate a virtual environment

A virtual environment ("venv") keeps this project's Python packages separate
from the rest of your system.

```bash
python3 -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate
```

You'll know it worked because your terminal prompt will now start with
`(venv)`. You'll need to run the `source` (or `venv\Scripts\activate`)
command again each time you open a new terminal to work on this project.

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

This installs:
- **fastapi** — the web framework that defines the `/weather/{city}` endpoint
- **uvicorn** — the ASGI server that actually runs the FastAPI app
- **requests** — for making HTTP calls to the Nominatim and OpenWeather APIs
- **python-dotenv** — for loading your API key out of the `.env` file (see
  below)

### 3. Add your API key

Your OpenWeather API key is a secret — anyone who has it can make requests
under your account and use up your quota. Because of this, it should never
be typed directly into `weather.py` or committed to git. Instead, it's kept
in a separate file called `.env`, which `.gitignore` explicitly excludes
from version control.

Create a file named `.env` in the project root (a copy of `.env.example`)
and put your key in it like this:

```
OPENWEATHER_API_KEY=your_actual_key_here
```

**How this connects to the Python code:** at the top of `weather.py`, this
line:

```python
from dotenv import load_dotenv
load_dotenv()
```

reads the `.env` file and copies its contents into the environment
variables for the current process — the same mechanism you'd use if you ran
`export OPENWEATHER_API_KEY=...` in your shell. Then, further down, this
line reads that value back out:

```python
api_key = os.environ.get("OPENWEATHER_API_KEY")
```

So `.env` is just a convenient, git-ignored place to store the key so you
don't have to `export` it manually every session, and `os.environ.get(...)`
is how the script actually retrieves it at runtime.

## Usage

With your virtual environment active and `.env` set up, start the server:

```bash
uvicorn weather:app --reload
```

`weather:app` means "the `app` object inside `weather.py`", and `--reload`
restarts the server automatically whenever you edit the code (handy while
developing). By default it listens on `http://127.0.0.1:8000`.

Then request weather for a city by putting its name in the URL path:

```bash
curl http://127.0.0.1:8000/weather/London
```

Example response:

```json
{
  "city": "London, Greater London, England, United Kingdom",
  "coordinates": {"lat": 51.5074, "lon": -0.1278},
  "temperature_fahrenheit": 64.8,
  "conditions": "scattered clouds"
}
```

You can request any city, e.g. `/weather/Tokyo` or `/weather/New York`
(your browser or `curl` will handle encoding the space). FastAPI also serves
interactive API docs at `http://127.0.0.1:8000/docs`.

## Troubleshooting

| Response | Likely cause |
|---|---|
| `500` with `"OPENWEATHER_API_KEY environment variable is not set."` | `.env` is missing, misnamed, or you're not running from the project root |
| `502` with `"Weather lookup failed: 401 ... Unauthorized"` | API key hasn't activated yet, or was copied with a typo/extra space |
| `404` with `"No location found for '...'"` | City name is misspelled or too ambiguous — try adding a country, e.g. `/weather/Springfield, US` |
| `ModuleNotFoundError` (`fastapi`, `requests`, `dotenv`, …) at startup | Virtual environment isn't activated, or `pip install -r requirements.txt` wasn't run |
