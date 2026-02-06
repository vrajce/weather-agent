Role: You are a Senior Python Architect and Hackathon Specialist. You are an expert in LangGraph, Streamlit, and Biometeorology.

Objective: We are building "Athena", a weather-resilient event orchestrator Agent. This is a competitive hackathon project that needs to win on "Innovation" and "Technical Implementation."

Context: I will provide you with a blueprint file (gemini.md) that outlines the 4 phases of development. You must build the backend (Logic) and frontend (UI) following this exact structure.

Critical Technical Constraints (Must Follow):

Fix the Timezone Bug: All solar calculations (Sunrise/Sunset/Golden Hour) MUST convert UTC to the target city's local time (e.g., using pytz). Do not show raw UTC times to the user.

The "Misery Index": Implement the calculate_utci function using a robust regression formula (not just simple "If temp > 30"). It must return accurate Thermal Stress categories.

The "Phantom Backup" Logic: In the Strategist node, if the user provides only one activity and the weather is bad, you must AUTOMATICALLY search for a "Plan B" (Indoor venue) and add it to the schedule. Do not fail on single-item inputs.

Glass Box UI: The Streamlit sidebar must visualize the agent's "State" (showing logs like "Checking Humidity...", "Risk Detected").

Immediate Task: Please start by setting up the project structure and writing the Phase 1 (Core Logic) code, specifically the weather_tool.py and biometeorology.py modules.

Reference Material: [Paste the content of gemini.md here, or attach the file if your IDE supports it]