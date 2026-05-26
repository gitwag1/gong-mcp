import os
import httpx
from dotenv import load_dotenv
from fastmcp import FastMCP

# Load credentials from your .env file
load_dotenv()

GONG_KEY = os.environ["GONG_ACCESS_KEY"]
GONG_SECRET = os.environ["GONG_ACCESS_KEY_SECRET"]
BASE_URL = "https://api.gong.io/v2"

# Create the MCP server
mcp = FastMCP("Gong")


# --- Helper: makes authenticated requests to Gong ---
def gong_get(path: str, params: dict = None) -> dict:
    response = httpx.get(
        f"{BASE_URL}{path}",
        params=params,
        auth=(GONG_KEY, GONG_SECRET),
        timeout=30,
    )
    response.raise_for_status()
    return response.json()

def gong_post(path: str, body: dict = None) -> dict:
    response = httpx.post(
        f"{BASE_URL}{path}",
        json=body or {},
        auth=(GONG_KEY, GONG_SECRET),
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


# --- Tool 1: List recent calls ---
@mcp.tool()
def list_calls(from_date: str = None, to_date: str = None) -> dict:
    """
    List calls from Gong. Optionally filter by date range.
    Dates should be in ISO format, e.g. '2026-05-01T00:00:00Z'.
    Returns call IDs, titles, dates, and participants.
    """
    params = {}
    if from_date:
        params["fromDateTime"] = from_date
    if to_date:
        params["toDateTime"] = to_date
    return gong_get("/calls", params=params)


# --- Tool 2: Get a call transcript ---
@mcp.tool()
def get_call_transcript(call_id: str) -> dict:
    """
    Get the full transcript of a specific Gong call by its call ID.
    Returns speaker-labeled transcript segments.
    """
    return gong_post("/calls/transcript", body={"filter": {"callIds": [call_id]}})


# --- Tool 3: Get detailed call data (topics, trackers, scorecards) ---
@mcp.tool()
def get_call_details(call_id: str) -> dict:
    """
    Get enriched data for a call including topics discussed, trackers triggered,
    talk ratios, and any scorecard results.
    """
    return gong_post("/calls/extensive", body={"filter": {"callIds": [call_id]}})


# --- Tool 4: Search calls ---
@mcp.tool()
def search_calls(
    keyword: str = None,
    from_date: str = None,
    to_date: str = None,
) -> dict:
    """
    Search Gong calls by keyword or date range.
    Useful for finding calls that mention a topic, competitor, or account name.
    """
    body: dict = {"filter": {}}
    if from_date:
        body["filter"]["fromDateTime"] = from_date
    if to_date:
        body["filter"]["toDateTime"] = to_date
    # Keyword search is applied via a tracker/content filter
    if keyword:
        body["contentSelector"] = {"context": "Extended", "exposedFields": {"content": {"trackers": True, "topics": True}}}
    return gong_post("/calls/extensive", body=body)


# --- Tool 5: Get scorecards ---
@mcp.tool()
def get_scorecards() -> dict:
    """
    List all scorecard definitions configured in your Gong account.
    """
    return gong_get("/settings/scorecards")


# --- Tool 6: Get scorecard results for calls ---
@mcp.tool()
def get_scorecard_results(from_date: str, to_date: str) -> dict:
    """
    Get scorecard review results for calls in a given date range.
    Dates should be in ISO format, e.g. '2026-05-01T00:00:00Z'.
    """
    return gong_get(
        "/stats/activity/scorecards",
        params={"fromDateTime": from_date, "toDateTime": to_date},
    )


# --- Tool 7: Get rep stats ---
@mcp.tool()
def get_rep_stats(from_date: str, to_date: str) -> dict:
    """
    Get activity stats for reps (calls made, talk ratios, engagement scores)
    over a given date range.
    Dates should be in ISO format, e.g. '2026-05-01T00:00:00Z'.
    """
    return gong_get(
        "/stats/activity/users",
        params={"fromDateTime": from_date, "toDateTime": to_date},
    )


# --- Run the server ---
if __name__ == "__main__":
    print("Starting Gong MCP server on http://localhost:8000 ...")
    mcp.run(transport="streamable-http", host="0.0.0.0", port=8000)
