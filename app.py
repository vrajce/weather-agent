import streamlit as st
import asyncio
from src.graph import create_graph

# Page Config
st.set_page_config(page_title="Athena: Weather-Resilient Orchestrator", page_icon="🌤️", layout="wide")

st.title("🛡️ Athena: Event Orchestrator")
st.markdown("### *Beyond Forecasting: Biometeorological Intelligence for Event Success*")

# Initialize Graph
if "graph" not in st.session_state:
    st.session_state.graph = create_graph()

# Sidebar: Brain Scan
st.sidebar.header("🧠 Athena's Brain Scan")
st.sidebar.info("This 'Glass Box' view shows the agent's internal reasoning in real-time.")

logs_container = st.sidebar.container()

# Main Interface
user_input = st.text_area("describe your event (e.g., 'Wedding photoshoot in Miami on July 15th at 2pm'):", height=100)

if st.button("Generate Resilient Itinerary"):
    if not user_input:
        st.warning("Please enter an event description.")
    else:
        with st.spinner("Athena is analyzing biometeorological conditions..."):
            # Run the agent
            # Note: graph.invoke is synchronous usually, but can be async. 
            # We'll use invoke for simplicity.
            
            initial_state = {"user_query": user_input, "logs": []}
            final_state = st.session_state.graph.invoke(initial_state)
            
            # Display Brain Scan (Logs)
            with logs_container:
                for log in final_state.get("logs", []):
                    if "Error" in log:
                        st.error(log)
                    elif "ALERT" in log or "Hazardous" in log:
                        st.warning(log)
                    else:
                        st.success(log) # Green for good/info
            
            # Display Final Itinerary
            st.subheader("✅ Final Resilient Itinerary")
            st.markdown(final_state.get("final_itinerary", "No itinerary generated."))
            
            # Edge Case / Wow Factor Display
            comfort = final_state.get("comfort_status", "Safe")
            if comfort == "Hazardous":
                st.error(f"**Status: {comfort}** - Athena has intervened to ensure safety.")
            elif comfort == "Caution":
                st.warning(f"**Status: {comfort}** - Precautions applied.")
            else:
                st.success(f"**Status: {comfort}** - Conditions are optimal.")

# Debug/Info
with st.expander("System Architecture"):
    st.markdown("""
    - **Planner (Node A):** Extracts intent using Gemini Flash.
    - **Analyst (Node B):** Calculates UTCI (Misery Index) & Golden Hour.
    - **Strategist (Node C):** Applies rescheduling logic & backup search.
    """)
