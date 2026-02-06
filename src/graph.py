from typing import TypedDict, List, Annotated
import os
import json
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field
from langchain_community.tools import DuckDuckGoSearchRun
from langgraph.graph import StateGraph, END

# Import Phase 1 Tools
from src.weather_tool import get_weather_forecast
from src.biometeorology import calculate_utci, get_solar_events

# Load env for API keys
load_dotenv()

# --- Step 2.1: Define Agent State ---
class AgentState(TypedDict):
    user_query: str
    location: str
    event_date: str
    activities: List[dict]  # [{"name": "Park", "type": "outdoor", "time": "14:00"}]
    weather_data: dict
    comfort_status: str     # "Safe", "Caution", "Hazardous"
    solar_data: dict
    final_itinerary: str
    logs: List[str]         # For the "Glass Box" UI feature

# --- Step 2.2: Node A - The "Planner" (Parser) ---

class Activity(BaseModel):
    name: str = Field(description="Name of the activity")
    type: str = Field(description="Type of activity: 'outdoor' or 'indoor'")
    time: str = Field(description="Estimated time in HH:MM 24hr format")

class PlanningOutput(BaseModel):
    location: str = Field(description="City or location mentioned")
    date: str = Field(description="Date of event in YYYY-MM-DD format (if not specified, assume today/tomorrow)")
    activities: List[Activity] = Field(description="List of planned activities")

def planner_node(state: AgentState):
    """
    Parses the user query to extract location, date, and activities.
    """
    print("--- Node A: Planner ---")
    
    # Initialize OpenAI client with Nebius endpoint
    client = OpenAI(
        base_url="https://api.tokenfactory.nebius.com/v1/",
        api_key=os.environ.get("NEBIUS_API_KEY")
    )
    
    current_date = datetime.now().strftime("%Y-%m-%d")
    
    system_prompt = f"""You are an expert event planner. Extract the location, date, and a list of activities from the user's request.
    If the user mentions specific times, use them. If not, estimate logical times.
    Classify each activity as 'outdoor' or 'indoor'.
    Current date is {current_date}. If 'today' or 'tomorrow' is used, resolve it to a date string.
    
    You MUST respond with a valid JSON object in this exact format:
    {{
        "location": "city name",
        "date": "YYYY-MM-DD",
        "activities": [
            {{"name": "activity name", "type": "outdoor or indoor", "time": "HH:MM"}}
        ]
    }}"""
    
    try:
        response = client.chat.completions.create(
            model="zai-org/GLM-4.7-FP8",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": state["user_query"]}
            ],
            temperature=0,
            response_format={"type": "json_object"}
        )
        
        # Parse JSON response
        result_text = response.choices[0].message.content.strip()
        
        # Debug: print raw response
        print(f"Raw API response: {result_text[:200]}")
        
        # Try to parse JSON
        if not result_text:
            raise ValueError("Empty response from API")
            
        # Try to extract JSON if wrapped in markdown
        if "```json" in result_text:
            result_text = result_text.split("```json")[1].split("```")[0].strip()
        elif "```" in result_text:
            result_text = result_text.split("```")[1].split("```")[0].strip()
            
        result = json.loads(result_text)
        
        # Validate required fields
        if "location" not in result or "date" not in result or "activities" not in result:
            raise ValueError(f"Missing required fields in response: {result}")
        
        logs = state.get("logs", [])
        logs.append(f"📍 Planner extracted: {result['location']} on {result['date']}")
        logs.append(f"📋 Found {len(result['activities'])} activities.")
        
        return {
            "location": result['location'],
            "event_date": result['date'],
            "activities": result['activities'],
            "logs": logs
        }
    except json.JSONDecodeError as e:
        logs = state.get("logs", [])
        logs.append(f"❌ Planner Error: Invalid JSON response - {str(e)}")
        print(f"ERROR in Planner Node (JSON): {e}")
        print(f"Response was: {result_text if 'result_text' in locals() else 'No response'}")
        return {"logs": logs}
    except Exception as e:
        logs = state.get("logs", [])
        logs.append(f"❌ Planner Error: {str(e)}")
        print(f"ERROR in Planner Node: {e}")
        return {"logs": logs}

# --- Step 2.3: Node B - The "Analyst" (Data Gathering) ---

def analyst_node(state: AgentState):
    """
    Gathers weather, solar, and calculates biometeorological indices.
    """
    print("--- Node B: Analyst ---")
    location = state.get("location")
    logs = state.get("logs", [])
    
    if not location:
        logs.append("⚠️ Execution halted: No location found (Planner failed).")
        return {"logs": logs, "comfort_status": "Error", "weather_data": {}, "solar_data": {}}
    
    date_str = state.get("event_date", datetime.now().strftime("%Y-%m-%d"))
    
    logs.append(f"📡 Analyst contacting weather satellites for {location}...")
    
    # 1. Weather
    weather = get_weather_forecast(location)
    if "error" in weather:
        logs.append(f"⚠️ Weather Tool Error: {weather['error']}")
        state["weather_data"] = {}
        state["comfort_status"] = "Unknown"
        state['logs'] = logs
        return state
        
    logs.append(f"🌤️ Weather: {weather['description']}, Temp: {weather['temp_c']}°C, Hum: {weather['humidity_percent']}%, Wind: {weather['wind_kph']}kph")
    
    # 2. UTCI / Misery Index
    utci_status = calculate_utci(weather['temp_c'], weather['humidity_percent'], weather['wind_kph'])
    logs.append(f"🌡️ UTCI Analysis: {utci_status}")
    
    # 3. Solar
    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        date_obj = datetime.now().date() # Fallback
        
    solar = get_solar_events(location, date_obj, weather.get('lat', 0.0), weather.get('lon', 0.0))
    logs.append(f"🌅 Solar Data: Sunset at {solar['sunset']}, Golden Hour: {solar['golden_hour_evening']}")
    
    comfort_status = "Safe"
    if "Strong Heat Stress" in utci_status or "Extreme" in utci_status:
        comfort_status = "Hazardous"
        logs.append("⚠️ SAFETY ALERT: High Thermal Stress Detected!")
    elif "Moderate" in utci_status:
        comfort_status = "Caution"
    
    return {
        "weather_data": weather,
        "comfort_status": comfort_status,
        "solar_data": solar,
        "logs": logs
    }

# --- Step 2.4: Node C - The "Strategist" (The Innovation Engine) ---

def strategist_node(state: AgentState):
    """
    Applies logic to swap activities, add buffers, or find backups.
    """
    print("--- Node C: Strategist ---")
    logs = state.get("logs", [])
    activities = state.get("activities", [])
    comfort = state.get("comfort_status", "Safe")
    weather = state.get("weather_data", {})
    
    # Safety check
    if not activities or not state.get("location"):
        return {"final_itinerary": "Unable to generate itinerary due to previous errors.", "logs": logs}
    
    logs.append("🧠 Strategist analyzing itinerary resilience...")
    
    final_itinerary_lines = []
    final_itinerary_lines.append(f"## Itinerary for {state['location']} on {state['event_date']}")
    final_itinerary_lines.append(f"**Conditions:** {weather.get('description', 'N/A')}, {weather.get('temp_c', 'N/A')}°C")
    final_itinerary_lines.append(f"**Biometeorology:** {state.get('solar_data', {}).get('golden_hour_evening', 'N/A')} is Golden Hour.")
    final_itinerary_lines.append("")
    final_itinerary_lines.append("| Time | Activity | Type | Status | Notes |")
    final_itinerary_lines.append("|---|---|---|---|---|")
    
    # Logic Block 1: The "Smart Swap" and Logic Block 3: "Feeding Buffer"
    # We iterate and modify.
    
    # Simple strategy: If Hazardous and Outdoor between 12:00 and 16:00, move it or warn.
    # If backup needed, search.
    
    search_tool = DuckDuckGoSearchRun()
    
    # CRITICAL: Phantom Backup for single activities
    # If only ONE activity and weather is hazardous, MUST add a backup
    needs_phantom_backup = (len(activities) == 1 and 
                           comfort in ["Hazardous", "Caution"] and 
                           activities[0]['type'] == 'outdoor')
    
    phantom_backup_added = False
    
    for i, act in enumerate(activities):
        note = ""
        status = "Confirmed"
        time_str = act['time']
        
        # Parse time to check for solar peak (approx 12-16)
        try:
            hour = int(time_str.split(':')[0])
        except:
            hour = 12 # Default
        
        # CRITICAL: Validate logical times for outdoor activities
        is_nighttime = (hour >= 22 or hour <= 5)
        is_early_morning = (6 <= hour <= 7)
        is_peak_heat = 11 <= hour <= 16
        
        # Check for illogical outdoor timing
        if act['type'] == 'outdoor' and is_nighttime:
            status = "**❌ ILLOGICAL TIME**"
            note = f"⚠️ {act['name']} scheduled at {time_str} (nighttime)! "
            
            # Suggest better time based on golden hour
            golden_hour = state.get('solar_data', {}).get('golden_hour_start', '17:00')
            note += f"Recommended: Reschedule to Golden Hour ({golden_hour}) for optimal lighting. "
            logs.append(f"⚠️ WARNING: Outdoor activity at {time_str} is illogical (nighttime)!")
        
        elif comfort == "Hazardous" and act['type'] == 'outdoor' and is_peak_heat:
            status = "**⚠️ HIGH RISK**"
            note = "⚠️ Extreme conditions detected! "
            
            # Logic Block 2: Phantom Backup
            if needs_phantom_backup and not phantom_backup_added:
                logs.append(f"🔍 PHANTOM BACKUP: Searching for safe indoor alternative...")
                backup_query = f"indoor activities {state['location']}"
                try:
                    backup_res = search_tool.run(backup_query)
                    if backup_res and len(backup_res) > 10:
                        suggestion = backup_res[:150].split('.')[0]
                        note += f"Backup Plan: {suggestion}. "
                        
                        # ADD the backup as a new activity
                        backup_activity = {
                            "name": "Indoor Backup Venue",
                            "type": "indoor",
                            "time": time_str
                        }
                        activities.append(backup_activity)
                        phantom_backup_added = True
                        logs.append("✅ Phantom Backup venue added to schedule!")
                    else:
                        note += "Consider indoor venues (museums, cafes, malls). "
                except Exception as e:
                    print(f"Search error: {e}")
                    note += "Recommend finding indoor shelter. "
            else:
                note += "Consider rescheduling to cooler hours. "
        
        elif act['type'] == 'outdoor' and is_early_morning:
            note = "🌅 Early morning - good choice for avoiding heat! "
        
        # Logic Block 3: Feeding Buffer
        # If outdoor, add buffer after
        
        final_itinerary_lines.append(f"| {act['time']} | {act['name']} | {act['type']} | {status} | {note} |")
        
        if comfort == "Hazardous" and act['type'] == 'outdoor':
             final_itinerary_lines.append(f"| {act['time']} (+45m) | 🛡️ COOLING BUFFER | Safety | **ADDED** | Rehydrate & seek shade. |")
             logs.append("🛡️ Added Safety Buffer.")

    final_text = "\n".join(final_itinerary_lines)
    
    return {
        "final_itinerary": final_text,
        "logs": logs
    }

# --- Graph Definition ---

def create_graph():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("planner", planner_node)
    workflow.add_node("analyst", analyst_node)
    workflow.add_node("strategist", strategist_node)
    
    workflow.set_entry_point("planner")
    workflow.add_edge("planner", "analyst")
    workflow.add_edge("analyst", "strategist")
    workflow.add_edge("strategist", END)
    
    return workflow.compile()
