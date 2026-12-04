import json
import urllib.parse
import urllib.request
 
 
def get_outdoor_temperature(city: str = "Sherbrooke,QC,CA", timeout_s: float = 5.0) -> float | None:
    """Fetch current outdoor temperature in Celsius via Open-Meteo geocoding + forecast."""
    try:
        geo_url = (
            "https://geocoding-api.open-meteo.com/v1/search?"
            + urllib.parse.urlencode({"name": city.split(",")[0], "count": 1})
        )
        with urllib.request.urlopen(geo_url, timeout=timeout_s) as resp:
            geo_data = json.loads(resp.read().decode("utf-8"))
 
        results = geo_data.get("results") or []
        if not results:
            return None
 
        lat = results[0]["latitude"]
        lon = results[0]["longitude"]
        wx_url = (
            "https://api.open-meteo.com/v1/forecast?"
            + urllib.parse.urlencode(
                {"latitude": lat, "longitude": lon, "current": "temperature_2m"}
            )
        )
        with urllib.request.urlopen(wx_url, timeout=timeout_s) as resp:
            wx_data = json.loads(resp.read().decode("utf-8"))
 
        temp = wx_data.get("current", {}).get("temperature_2m")
        return round(float(temp), 1) if temp is not None else None
    except Exception:
        return None