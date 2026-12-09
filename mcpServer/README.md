# MCP Server: Open-Meteo Weather API

This is a beginner-friendly learning project for building a **Model Context Protocol (MCP)** server that fetches live weather data from the Open-Meteo API.

---

## Step-by-Step Guide (9 Steps)

### Step 1: Open the Project Folder
Navigate to the `mcpServer` directory in your terminal:

```bash
cd mcpServer
```

### Step 2: Create and Activate a Virtual Environment (`venv`)
A virtual environment keeps this project's Python packages isolated from the rest of your computer.

```bash
python3 -m venv venv
source venv/bin/activate
```

*(If `venv` already exists, just run `source venv/bin/activate`.)*

### Step 3: Install Dependencies
Install the required libraries listed in `requirements.txt`:

```bash
pip install -r requirements.txt
```

### Step 4: Import the Required Libraries
In `mcp_server.py`, we import `requests` (to make HTTP calls to the Open-Meteo API) and `FastMCP` (to turn Python functions into MCP tools):

```python
import requests
from fastmcp import FastMCP
```

### Step 5: Create the MCP Server Instance
Give your MCP server a clear name so AI clients know what it is:

```python
mcp = FastMCP("Open-Meteo Weather Server")
```

### Step 6: Register the Tool with `@mcp.tool()`
Use the `@mcp.tool()` decorator above `get_current_weather(latitude: float, longitude: float) -> dict` so AI clients can discover and call it.

- **Type hints (`float`)** tell the AI to send numbers, not city names.
- **Docstrings (`"""..."""`)** explain what the tool does and what `latitude` and `longitude` mean, so the AI can supply coordinates automatically.

### Step 7: Call the Open-Meteo API
Inside `get_current_weather`, send a `GET` request to Open-Meteo with the coordinates and requested fields (`temperature_2m` and `wind_speed_10m`):

```python
url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": latitude,
    "longitude": longitude,
    "current": "temperature_2m,wind_speed_10m",
}
response = requests.get(url, params=params, timeout=10)
response.raise_for_status()
```

### Step 8: Parse and Return the Weather Data
Convert the JSON response into a Python dictionary and return the current weather and units:

```python
data = response.json()
return {
    "latitude": data.get("latitude"),
    "longitude": data.get("longitude"),
    "current": data.get("current", {}),
    "units": data.get("current_units", {}),
}
```

### Step 9: Run the MCP Server
Start the server from your terminal (with `venv` activated):

```bash
python mcp_server.py
```

Your MCP server is now running and ready for an AI client to connect!

---

## Dependencies

- **`fastmcp==0.4.0`**: A Python framework for building Model Context Protocol (MCP) servers. It handles the MCP protocol, tool registration, and communication with MCP clients (like AI assistants) so you can expose Python functions as tools.
- **`requests==2.31.0`**: An HTTP client library used to make API calls to the Open-Meteo Weather API and fetch weather data.
- **`python-dotenv>=1.0.1`**: Loads environment variables from a `.env` file into `os.environ`, keeping configuration and secrets separate from your code.
