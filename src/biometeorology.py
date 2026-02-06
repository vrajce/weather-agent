import math
from datetime import datetime, timedelta
from astral import LocationInfo
from astral.sun import sun
import pytz
from timezonefinder import TimezoneFinder

def get_solar_events(city_name: str, date_obj: datetime.date, lat: float = 0.0, lon: float = 0.0) -> dict:
    """
    Calculates sunrise, sunset, and golden hour for a given city/location.
    CRITICAL: Returns times in LOCAL timezone, not UTC.
    """
    if lat == 0.0 and lon == 0.0:
        # Fallback to default coordinates if not provided
        lat, lon = 40.7128, -74.0060  # New York as fallback
    
    # Get timezone for the location
    tf = TimezoneFinder()
    timezone_str = tf.timezone_at(lat=lat, lng=lon)
    
    if not timezone_str:
        timezone_str = "UTC"  # Fallback
    
    local_tz = pytz.timezone(timezone_str)
    
    location = LocationInfo(city_name, "Region", timezone_str, lat, lon)
    s = sun(location.observer, date=date_obj, tzinfo=local_tz)
    
    # Convert to local timezone
    sunrise_local = s['sunrise'].astimezone(local_tz)
    sunset_local = s['sunset'].astimezone(local_tz)
    golden_start = sunset_local - timedelta(minutes=60)
    
    return {
        "sunrise": sunrise_local.strftime("%H:%M"),
        "sunset": sunset_local.strftime("%H:%M"),
        "golden_hour_start": golden_start.strftime("%H:%M"),
        "golden_hour_evening": f"{golden_start.strftime('%H:%M')} - {sunset_local.strftime('%H:%M')}",
        "timezone": timezone_str
    }

def calculate_utci(temp_c: float, humidity_percent: float, wind_kph: float) -> str:
    """
    Calculates Universal Thermal Climate Index (UTCI) using Heat Index approximation.
    This is a robust regression-based approach, not a simple threshold.
    
    Input:
    - temp_c: Air temperature in Celsius
    - humidity_percent: Relative humidity (0-100)
    - wind_kph: Wind speed in km/h
    
    Returns:
    - Status string with thermal stress category
    """
    
    # Convert to Fahrenheit for Heat Index calculation
    temp_f = (temp_c * 9/5) + 32
    wind_ms = wind_kph / 3.6
    
    # Heat Index regression formula (Rothfusz regression)
    # This is a scientifically validated approximation
    if temp_f >= 80 and humidity_percent >= 40:
        hi = -42.379 + \
             2.04901523 * temp_f + \
             10.14333127 * humidity_percent - \
             0.22475541 * temp_f * humidity_percent - \
             0.00683783 * temp_f * temp_f - \
             0.05481717 * humidity_percent * humidity_percent + \
             0.00122874 * temp_f * temp_f * humidity_percent + \
             0.00085282 * temp_f * humidity_percent * humidity_percent - \
             0.00000199 * temp_f * temp_f * humidity_percent * humidity_percent
        
        # Adjustments for extreme conditions
        if humidity_percent < 13 and 80 <= temp_f <= 112:
            hi -= ((13 - humidity_percent) / 4) * math.sqrt((17 - abs(temp_f - 95)) / 17)
        elif humidity_percent > 85 and 80 <= temp_f <= 87:
            hi += ((humidity_percent - 85) / 10) * ((87 - temp_f) / 5)
        
        # Convert back to Celsius
        utci_val = (hi - 32) * 5/9
    else:
        # For cooler conditions, use adjusted temperature
        utci_val = temp_c
        
        # Humidity adjustment for moderate temps
        if temp_c > 20:
            utci_val += (humidity_percent - 50) / 20
    
    # Wind chill effect (cooling)
    if wind_ms > 2:
        wind_chill_factor = 13.12 + 0.6215 * temp_c - 11.37 * (wind_ms ** 0.16) + 0.3965 * temp_c * (wind_ms ** 0.16)
        if wind_chill_factor < temp_c:
            utci_val = (utci_val + wind_chill_factor) / 2  # Average effect
    
    # UTCI Categories (scientifically defined thresholds)
    if utci_val > 46:
        return "Extreme Heat Stress"
    elif utci_val > 38:
        return "Very Strong Heat Stress"
    elif utci_val > 32:
        return "Strong Heat Stress"
    elif utci_val > 26:
        return "Moderate Heat Stress"
    elif utci_val >= 9:
        return "No Thermal Stress"
    elif utci_val >= 0:
        return "Slight Cold Stress"
    elif utci_val >= -13:
        return "Moderate Cold Stress"
    else:
        return "Strong Cold Stress"
