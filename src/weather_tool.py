import os
import requests
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_weather_forecast(location: str) -> Dict[str, Any]:
    """
    Fetches weather capability for a given location using OpenWeatherMap.
    Returns a dictionary with consolidated weather data.
    """
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise ValueError("OPENWEATHER_API_KEY not found in environment variables.")

    # 1. Geocoding to get lat/lon (needed for One Call or accurate forecast)
    # Using standard current weather endpoint for simplicity as per "Free Tier" usually
    # But usually creating a robust tool means handling the geo lookup.
    
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": location,
        "appid": api_key,
        "units": "metric" # Celsius, m/s
    }
    
    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        data = response.json()
        
        # Extract needed fields
        # Data Needed: Temp, Humidity, Wind Speed, Cloud Cover (%), Rain Probability.
        
        # Note: Standard 'weather' endpoint doesn't always give "Rain Probability" (pop).
        # "pop" is available in the 'forecast' endpoint. 
        # For this prototype, we'll try to get it if available or defaults.
        # Alternatively, we should check the 'forecast' endpoint.
        
        # Let's switch to 'forecast' to get pop if needed, but current weather is 'now'.
        # The prompt implies "Forecasting", so let's use the 5 day / 3 hour forecast endpoint?
        # prompt: "get_weather_forecast(location)"
        
        # Strategy: Get current weather for immediate conditions (for testing) 
        # OR get forecast. Let's get the standard Current Weather for "Now" checking 
        # and maybe a forecast check.
        # However, for UTCI and planning, we usually look ahead.
        # Let's use the forecast endpoint: api.openweathermap.org/data/2.5/forecast
        
        forecast_url = "http://api.openweathermap.org/data/2.5/forecast"
        f_params = {
            "q": location,
            "appid": api_key,
            "units": "metric",
            "cnt": 8 # Get next 24 hours (3hr intervals * 8)
        }
        
        f_response = requests.get(forecast_url, params=f_params)
        f_response.raise_for_status()
        f_data = f_response.json()
        
        # Get the first slot (soonest forecast) or aggregate?
        # Let's take the first prediction slot for simplicity of "checking the date"
        # In a real agent, we'd find the slot matching 'event_date'.
        
        current = f_data['list'][0]
        
        weather_info = {
            "temp_c": current['main']['temp'],
            "humidity_percent": current['main']['humidity'],
            "wind_kph": current['wind']['speed'] * 3.6, # m/s to kph
            "cloud_cover_percent": current['clouds']['all'],
            "rain_prob": current.get('pop', 0) * 100, # pop is 0..1
            "description": current['weather'][0]['description'],
            "city": f_data['city']['name'],
            "lat": f_data['city']['coord']['lat'],
            "lon": f_data['city']['coord']['lon']
        }
        
        return weather_info

    except requests.exceptions.RequestException as e:
        return {"error": str(e)}

if __name__ == "__main__":
    # Test
    try:
        print(get_weather_forecast("London"))
    except Exception as e:
        print(e)
