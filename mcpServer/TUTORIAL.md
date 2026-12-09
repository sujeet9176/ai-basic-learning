# Beginner's Guide: Building Your First MCP Server (Open-Meteo Weather)

Think of an **MCP server** like a **waiter** at a restaurant:
- **The AI (like Claude or Antigravity)** is the customer who wants to know the weather.
- **The Open-Meteo API** is the kitchen that actually makes the weather data.
- **Your MCP Server** is the waiter who takes the AI's order (`latitude` and `longitude`), runs to the kitchen (calls Open-Meteo), and brings back the answer!

---

## Step 1: Set Up Your Project Folder and Tools

Open your terminal in the `mcpServer` folder and activate your virtual environment (`venv`) so Python knows where your installed packages live:

```bash
source venv/bin/activate
```

*(If you haven't installed the packages yet, run `pip install -r requirements.txt`.)*

---

## Step 2: Create the MCP Server (`mcp_server.py`)

Here is the complete code with comments explaining every single line:

```python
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
```

---

## Step 3: Why Docstrings & Type Hints Are the Secret Superpower

Notice two things in `def get_current_weather(latitude: float, longitude: float) -> dict:`:

1. **Type hints (`latitude: float`)**: Tells the AI *"Don't send me the word `'Paris'`—send me a decimal number like `48.85`!"*
2. **Docstring (`"""..."""`)**: The AI cannot read your mind, but it **does** read your docstring. Because you clearly explained `Args: latitude: ...`, if a user asks *"What's the weather in Tokyo?"*, the AI automatically looks up Tokyo's coordinates (`35.68, 139.69`) and fills them in for you!

---

## Step 4: Run Your Server

In your terminal (with `venv` activated), run:

```bash
python mcp_server.py
```

Your MCP server is now running and waiting for an AI client to connect and ask for the weather!


## Dependencies

- **`fastmcp==0.4.0`**: A Python framework for building Model Context Protocol (MCP) servers. It handles the MCP protocol, tool registration, and communication with MCP clients (like AI assistants) so you can expose Python functions as tools.
- **`requests==2.31.0`**: An HTTP client library used to make API calls to the Open-Meteo Weather API and fetch weather data.
- **`python-dotenv>=1.0.1`**: Loads environment variables from a `.env` file into `os.environ`, keeping configuration and secrets separate from your code.

---

## Step 5: Test Your Server with `weather_client.py`

Instead of waiting for an AI app, you can test your server yourself using `weather_client.py`—think of it as a **practice customer** that orders weather from your waiter!

`weather_client.py`:
1. **Starts `mcp_server.py`** in the background.
2. **Asks what tools are available** (`list_tools`).
3. **Calls `get_current_weather`** with sample coordinates (`44.65, -93.24`).
4. **Prints the weather result** returned by your server.

Run it in your terminal (with `venv` activated):

```bash
python weather_client.py
```

---

## Step 5: Test Your Server with `weather_client.py`

Instead of waiting for an AI app, you can test your server yourself using `weather_client.py`—think of it as a **practice customer** that orders weather from your waiter!

`weather_client.py`:
1. **Starts `mcp_server.py`** in the background.
2. **Asks what tools are available** (`list_tools`).
3. **Calls `get_current_weather`** with sample coordinates (`44.65, -93.24`).
4. **Prints the weather result** returned by your server.

Run it in your terminal (with `venv` activated):

```bash
python weather_client.py
```
