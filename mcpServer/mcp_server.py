# 1. Import the tools we need
import requests  # Used to talk to websites/APIs over the internet
from fastmcp import FastMCP  # The framework that turns Python functions into MCP tools

# 2. Create our MCP Server and give it a friendly name
mcp = FastMCP("Open-Meteo Weather Server")


# 3. Use @mcp.tool() to tell FastMCP:
#    "Hey! Any AI client connected to this server is allowed to call this function."
@mcp.tool()
def get_current_weather(latitude: float, longitude: float) -> dict:
    """
    Get the current temperature and wind speed for a specific location.

    Why this docstring matters:
    The AI reads this description to understand WHEN to use this tool
    and WHAT numbers to pass into latitude and longitude!

    Args:
        latitude: The north-south coordinate of the location (e.g., 44.65 for Lakeville, MN).
        longitude: The east-west coordinate of the location (e.g., -93.24 for Lakeville, MN).

    Returns:
        A dictionary containing the current temperature (in °C) and wind speed (in km/h).
    """
    # 4. The Open-Meteo web address (API endpoint)
    url = "https://api.open-meteo.com/v1/forecast"

    # 5. Parameters we send to Open-Meteo (just like ?latitude=44.65&longitude=-93.24&current=...)
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,wind_speed_10m",
    }

    # 6. Ask Open-Meteo for the weather (timeout=10 means give up if it takes > 10 seconds)
    response = requests.get(url, params=params, timeout=10)

    # 7. If something went wrong (like no internet or bad URL), stop and show an error
    response.raise_for_status()

    # 8. Convert the JSON text from Open-Meteo into a Python dictionary
    data = response.json()

    # 9. Grab just the "current" weather section and return it to the AI
    return {
        "latitude": data.get("latitude"),
        "longitude": data.get("longitude"),
        "current": data.get("current", {}),
        "units": data.get("current_units", {}),
    }


# 10. Start the server when we run this file directly
if __name__ == "__main__":
    mcp.run()
