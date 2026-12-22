"""Local salon finder: an MCP server backed by free OpenStreetMap data."""
import math

import httpx
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("salon-finder")

# OpenStreetMap's public services ask every app to identify itself.
HEADERS = {"User-Agent": "salon-finder-mcp/1.0 (personal learning project)"}
GEOCODE_URL = "https://nominatim.openstreetmap.org/search"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"

SALON_TYPES = {
    "hair": ['["shop"="hairdresser"]'],
    "beauty": ['["shop"="beauty"]'],
    "all": ['["shop"="hairdresser"]', '["shop"="beauty"]'],
}


def get_json(method: str, url: str, **kwargs):
    """Call a web service and return its JSON, with a readable error."""
    try:
        response = httpx.request(method, url, headers=HEADERS, timeout=40, **kwargs)
        response.raise_for_status()
        return response.json()
    except (httpx.HTTPError, ValueError) as error:
        raise RuntimeError(f"Map service failed, try again in a minute: {error}")


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Straight-line distance between two points (haversine formula)."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((p2 - p1) / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 2 * 6371 * math.asin(math.sqrt(a))


def address_of(tags: dict) -> str:
    street = " ".join(filter(None, [tags.get("addr:housenumber"), tags.get("addr:street")]))
    parts = [street, tags.get("addr:city"), tags.get("addr:postcode")]
    return ", ".join(p for p in parts if p) or "not listed"


@mcp.tool()
def find_salons(location: str, radius_km: float = 3, salon_type: str = "all",
                limit: int = 10) -> dict:
    """Find hair and beauty salons near a place, nearest first.

    Args:
        location: City, neighborhood, ZIP code or address, e.g. "Downtown San Jose, CA".
        radius_km: Search radius in kilometers (0.1 to 20).
        salon_type: "hair", "beauty" or "all".
        limit: Maximum number of results (1 to 30).
    """
    if salon_type not in SALON_TYPES:
        raise ValueError('salon_type must be "hair", "beauty" or "all"')
    radius_km = min(max(radius_km, 0.1), 20)
    limit = min(max(limit, 1), 30)

    places = get_json("GET", GEOCODE_URL,
                      params={"q": location, "format": "json", "limit": 1})
    if not places:
        return {"message": f"Could not find the location: {location}", "salons": []}
    lat, lon = float(places[0]["lat"]), float(places[0]["lon"])

    around = f"(around:{int(radius_km * 1000)},{lat},{lon})"
    selectors = "".join(f"nwr{f}{around};" for f in SALON_TYPES[salon_type])
    query = f"[out:json][timeout:30];({selectors});out center tags;"
    elements = get_json("POST", OVERPASS_URL, data={"data": query}).get("elements", [])

    salons = []
    for element in elements:
        tags = element.get("tags", {})
        point = element.get("center", element)  # buildings report a center point
        if "name" not in tags or "lat" not in point:
            continue
        salons.append({
            "name": tags["name"],
            "type": "hair" if tags.get("shop") == "hairdresser" else "beauty",
            "distance_km": round(distance_km(lat, lon, point["lat"], point["lon"]), 2),
            "address": address_of(tags),
            "phone": tags.get("phone") or tags.get("contact:phone") or "not listed",
            "website": tags.get("website") or tags.get("contact:website") or "not listed",
            "opening_hours": tags.get("opening_hours", "not listed"),
            "map": f"https://www.openstreetmap.org/{element['type']}/{element['id']}",
        })
    salons.sort(key=lambda s: s["distance_km"])

    return {
        "searched_near": places[0].get("display_name", location),
        "total_found": len(salons),
        "salons": salons[:limit],
        "source": "Data © OpenStreetMap contributors",
    }


if __name__ == "__main__":
    mcp.run()  # talks to Claude Desktop over stdio
