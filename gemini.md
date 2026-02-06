```markdown
# 🚀 Project Athena: Implementation Blueprint
**Target:** GenAI Builders Hackathon 2026 - Use Case 5 (Autonomous Agent)
**Goal:** Build "Athena" – A Weather-Resilient Event Orchestrator that goes beyond basic forecasting to ensure event success using Biometeorology and Adaptive Scheduling.

---

## 🛠️ Phase 1: The "Biometeorological" Foundation (Core Logic)
*Goal: Build the mathematical and data tools first. These are the "sensors" for our agent.*

### Step 1.1: Setup & Dependencies
Create a `requirements.txt` with these innovative libraries:
```txt
langgraph
langchain-google-genai
streamlit
requests
astral      # For Golden Hour/Solar calculations
pydantic
duckduckgo-search # For finding "Plan B" venues

```

### Step 1.2: The "Misery Index" Function (Innovation Key)

**Task:** Implement the `calculate_utci` function.

* **Why:** We need to prove we aren't just checking "Rain." We are checking "Human Stress."
* **Logic:**
* Input: `temp_c`, `humidity_percent`, `wind_kph`.
* **Math:** Use the simplified regression formula for UTCI (Universal Thermal Climate Index).
* **Output:** Returns a status string:
* "No Thermal Stress" (Comfortable)
* "Moderate Heat Stress" (Caution)
* "Strong Heat Stress" (Danger - Trigger Rescheduling)


* *Note:* If UTCI > 38°C, the Agent *must* flag outdoor activities as "High Risk."



### Step 1.3: The "Golden Hour" Calculator

**Task:** Implement `get_solar_events(city, date)`.

* **Why:** Demonstrates "Domain Expertise" for photoshoots/weddings.
* **Logic:**
* Use `astral` library.
* Calculate `sunrise`, `sunset`, `golden_hour_start` (Sun at 6° elevation).
* **Output:** Precise times (e.g., "18:12 PM").



### Step 1.4: The Weather Tool Wrapper

**Task:** Create a robust function `get_weather_forecast(location)`.

* **API:** OpenWeatherMap (Free Tier).
* **Data Needed:** Temp, Humidity, Wind Speed, Cloud Cover (%), Rain Probability.

---

## 🧠 Phase 2: The "Agent Brain" (LangGraph Architecture)

*Goal: Build the Cyclic State Graph that "thinks" and "replans."*

### Step 2.1: Define Agent State

Create a `TypedDict` to hold the memory:

```python
class AgentState(TypedDict):
    user_query: str
    location: str
    event_date: str
    activities: List[dict]  # [{"name": "Park", "type": "outdoor", "time": "14:00"}]
    weather_data: dict
    comfort_status: str     # "Safe" or "Hazardous"
    solar_data: dict
    final_itinerary: str
    logs: List[str]         # For the "Glass Box" UI feature

```

### Step 2.2: Node A - The "Planner" (Parser)

**Task:** Use Gemini Flash to extract structured data from user text.

* **Prompt:** "Extract location, date, and a list of activities with estimated times. If only one activity is given, label it."
* **Output:** Populates `state['activities']`.

### Step 2.3: Node B - The "Analyst" (Data Gathering)

**Task:** Run the tools from Phase 1.

* **Action:**
* Call `get_weather_forecast`.
* Call `calculate_utci` using the weather data.
* Call `get_solar_events`.
* Update `state['logs']` with findings (e.g., "Detected High Humidity: 85%").



### Step 2.4: Node C - The "Strategist" (The Innovation Engine)

**Task:** The core logic node that decides *what to do*.

* **Logic Block 1: The "Smart Swap" (mAOR)**
* *Check:* If `comfort_status` == "Hazardous" AND activity is "Outdoor".
* *Action:* Check if there is a later Indoor activity. **SWAP** their times.


* **Logic Block 2: The "Phantom Backup"**
* *Check:* If risk is high BUT only 1 activity exists.
* *Action:* Use `DuckDuckGo` to find an indoor venue (e.g., "Museums in [City]"). Add it to the schedule as a "Safe Haven."


* **Logic Block 3: The "Feeding Buffer"**
* *Action:* Insert a 45-minute "Weather Buffer" slot after any high-risk outdoor activity.



---

## 🖥️ Phase 3: The "Glass Box" UI (Streamlit)

*Goal: Visualize the intelligence so judges SEE the logic.*

### Step 3.1: Layout

* **Main Column:** The Chat Interface & Final Itinerary.
* **Sidebar:** "Athena's Brain Scan" (Debug View).

### Step 3.2: The "Brain Scan" Component

**Task:** Use `st.expander` or `st.status` to show the `state['logs']`.

* **Visuals:**
* "🌡️ Checking Biometeorology..."
* "⚠️ High Heat Stress Detected (UTCI 39°C)"
* "🔄 Initiating Smart Swap Protocol..."
* "🛡️ Buffers Applied."



### Step 3.3: The Resilient Itinerary

**Task:** Render the final plan as a Markdown Table.

* **Columns:** Time | Activity | Status | Notes
* **Highlighting:** Use formatting to highlight changes:
* `**SWAPPED**`: For moved items.
* `🛡️ BUFFER`: For safety slots.



---

## ✅ Phase 4: Polish & Pitch

*Goal: Final touches to maximize score.*

### Step 4.1: The "Wow" Messages

Ensure the final text output sounds professional:

* *Bad:* "It is hot."
* *Athena:* "Current UTCI indicates 'Strong Heat Stress.' I have prioritized indoor venues during peak solar hours (12-4 PM)."

### Step 4.2: Edge Case Test

* Run the "Single Activity" test: Input "Picnic at 2 PM".
* Verify Athena automatically adds a "Mall" or "Cafe" backup plan.

```

```