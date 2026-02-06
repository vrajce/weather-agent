# 🛡️ Project Athena: Weather-Resilient Event Orchestrator

An autonomous AI agent that uses **biometeorological intelligence** to create resilient event itineraries. Built with LangGraph, Google Gemini, and Streamlit.

## 🌟 Features

- **UTCI (Misery Index)**: Calculates thermal stress beyond simple temperature
- **Golden Hour Calculation**: Optimal lighting times for photography/events
- **Smart Rescheduling**: Automatically swaps outdoor/indoor activities based on weather risk
- **Phantom Backup**: Suggests alternative indoor venues when conditions are hazardous
- **Glass Box UI**: Visualizes the agent's decision-making process in real-time

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Activate virtual environment
venv\Scripts\activate

# Install packages (already done if you followed setup)
pip install -r requirements.txt
```

### 2. Configure API Keys

Edit `.env` file and add your API keys:

```env
OPENWEATHER_API_KEY=your_actual_openweather_key
GOOGLE_API_KEY=your_actual_google_ai_key
```

**Get API Keys:**
- OpenWeatherMap: https://openweathermap.org/api (Free tier available)
- Google AI Studio: https://aistudio.google.com/app/apikey

### 3. Run the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 🧪 Testing

Run the test suite to verify everything works:

```bash
python test_suite.py
```

## 📁 Project Structure

```
Weather Agent/
├── app.py                      # Streamlit UI (Glass Box interface)
├── src/
│   ├── graph.py               # LangGraph agent (Planner, Analyst, Strategist)
│   ├── biometeorology.py      # UTCI & Solar calculations
│   └── weather_tool.py        # OpenWeatherMap API wrapper
├── requirements.txt           # Python dependencies
├── .env                       # API keys (DO NOT COMMIT)
└── test_suite.py             # Verification tests
```

## 🧠 Architecture

### Agent Nodes (LangGraph)

1. **Planner Node**: Extracts location, date, and activities using Gemini Flash
2. **Analyst Node**: Gathers weather data, calculates UTCI, and solar events
3. **Strategist Node**: Applies rescheduling logic, adds safety buffers, finds backups

### Innovation Features

- **mAOR (Adaptive Rescheduling)**: Swaps outdoor activities to safer times
- **Biometeorological Analysis**: Uses UTCI instead of simple temperature
- **Safety Buffers**: Adds 45-minute cooling periods after high-risk outdoor activities

## 🎯 Example Usage

Try these prompts in the app:

```
Wedding photoshoot in Miami on July 15th at 2pm
```

```
Picnic at Central Park tomorrow at noon, then museum visit at 3pm
```

```
Outdoor concert in Phoenix at 1pm
```

## 🐛 Troubleshooting

### "ModuleNotFoundError"
- Make sure virtual environment is activated: `venv\Scripts\activate`
- Reinstall dependencies: `pip install -r requirements.txt`

### "API Key Error"
- Check `.env` file has valid keys (no quotes, no spaces)
- Verify keys work by running `python test_suite.py`

### "KeyError: location"
- This means the Planner failed (usually API key issue)
- Check terminal output for "ERROR in Planner Node: ..." message
- Verify GOOGLE_API_KEY is set correctly

## 📝 Notes

- **UTCI Calculation**: Currently uses a simplified approximation. For production, consider using the full polynomial or `pythermalcomfort` library.
- **DuckDuckGo Search**: Used for finding backup venues. May be rate-limited.
- **Solar Events**: Requires valid lat/lon coordinates from weather API.

## 🏆 Built For

GenAI Builders Hackathon 2026 - Use Case 5 (Autonomous Agent)

---

**Status**: ✅ All core features implemented and tested
