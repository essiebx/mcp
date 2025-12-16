from mcp.server.fastmcp import FastMCP
import requests

mcp = FastMCP("Weather Service")

# A simple dictionary to map some Alaska city names to coordinates.
# You can expand this with more locations from https://open-meteo.com/en/docs/geocoding-api
ALASKA_LOCATIONS = {
    "anchorage": {"latitude": 61.2181, "longitude": -149.9003},
    "fairbanks": {"latitude": 64.8378, "longitude": -147.7164},
    "juneau": {"latitude": 58.3019, "longitude": -134.4197},
    "nome": {"latitude": 64.5011, "longitude": -165.4064},
    "barrow": {"latitude": 71.2906, "longitude": -156.7886}
}

@mcp.tool()
def get_weather(location: str) -> str:
    """Get the current weather for a specified Alaska location (e.g., Anchorage, Fairbanks)."""
    
    # Convert input to lowercase and check our dictionary
    location_key = location.strip().lower()
    
    if location_key not in ALASKA_LOCATIONS:
        return f"Sorry, I don't have coordinates for '{location}'. Try 'Anchorage' or 'Fairbanks'."
    
    coords = ALASKA_LOCATIONS[location_key]
    
    try:
        # Build the API request URL for Open-Meteo
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": coords["latitude"],
            "longitude": coords["longitude"],
            "current": "temperature_2m,weather_code,wind_speed_10m",
            "temperature_unit": "celsius",  # Get temps in °C
            "wind_speed_unit": "mph",
            "timezone": "auto"
        }
        
        # Make the HTTP GET request
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()  # Raises an exception for bad status codes (4xx or 5xx)
        weather_data = response.json()
        
        # Extract the data from the JSON response
        current = weather_data.get("current", {})
        temp = current.get("temperature_2m", "N/A")
        weather_code = current.get("weather_code", "N/A")
        wind_speed = current.get("wind_speed_10m", "N/A")
        
        # You can create more descriptive text based on the weather_code.
        # For simplicity, we'll just use the code. See Open-Meteo docs for code meanings.
        return (f"Current weather in {location.title()}: "
                f"{temp}°C, Weather Code {weather_code}, Wind {wind_speed} mph.")
                
    except requests.exceptions.RequestException as e:
        return f"Error fetching weather data: {e}"

# Keep your resource and prompt functions if you want
@mcp.resource("weather://{location}")
def weather_resource(location: str) -> str:
    """Provide weather data as a resource."""
    # You can reuse the logic from the tool function here
    return f"Weather data resource for {location}"

if __name__ == "__main__":
    mcp.run()