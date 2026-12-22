# Salon Finder (MCP server)

Ask Claude "Find hair salons near downtown San Jose" and it uses this tool to answer.
Data comes from OpenStreetMap: free, no API key. It has no star ratings and some listings are incomplete.

## Files
| File | What it is |
|---|---|
| `server.py` | The code (your tool) |
| `requirements.txt` | Libraries it needs |
| `claude_desktop_config.json` | Tells Claude Desktop how to start the tool |

## Setup

1. Install [Python](https://www.python.org/downloads/) 3.10 or newer and [Claude Desktop](https://claude.ai/download).
2. Put these files in a folder named `salon-finder` in your user folder.
3. Open a terminal in that folder and run the commands for your computer.

Windows:

    py -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt

Mac:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt

4. In Claude Desktop, open **Settings > Developer > Edit Config**.
5. Copy in the contents of `claude_desktop_config.json` and replace `YOUR_NAME` with your user name.
   If the file already has `mcpServers`, add only the `"salon-finder"` entry inside it.

   On Mac, use these paths instead:

       "command": "/Users/YOUR_NAME/salon-finder/.venv/bin/python",
       "args": ["/Users/YOUR_NAME/salon-finder/server.py"]

6. Quit Claude Desktop completely and open it again.

## Try it
- "Find hair salons near downtown San Jose."
- "Show beauty salons within 5 km of 95112."

Allow the tool when Claude asks.

## If it does not work
- **Tool not showing:** check both paths and the commas in the config, then restart.
- **See the error:** look in the logs (Windows `%APPDATA%\Claude\logs`, Mac `~/Library/Logs/Claude`).
- **Map service failed:** the free servers are sometimes busy. Wait a minute and retry.
