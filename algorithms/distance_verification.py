import os
import math
import requests
from dotenv import load_dotenv

load_dotenv()
DIST_API_KEY = os.getenv("DIST_API_KEY")


def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0
    dLat = math.radians(lat2 - lat1)
    dLon = math.radians(lon2 - lon1)

    a = (
        math.sin(dLat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dLon / 2) ** 2
    )
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def compute_local_path_distance(coords_path):
    """Somme des distances haversine sur tout le chemin."""
    total = 0.0
    for i in range(len(coords_path) - 1):
        lat1, lon1 = coords_path[i]
        lat2, lon2 = coords_path[i + 1]
        total += haversine(lat1, lon1, lat2, lon2)
    return total


def compute_api_path_distance(coords_path):

    if not DIST_API_KEY:
       
        return None

    base_url = "https://api.distancematrix.ai/maps/api/distancematrix/json"
    total = 0.0

    for i in range(len(coords_path) - 1):
        lat1, lon1 = coords_path[i]
        lat2, lon2 = coords_path[i + 1]

        params = {
            "origins": f"{lat1},{lon1}",
            "destinations": f"{lat2},{lon2}",
            "key": DIST_API_KEY,
        }

        try:
            resp = requests.get(base_url, params=params, timeout=5)
            resp.raise_for_status()
            data = resp.json()

            elem = data["rows"][0]["elements"][0]


            crow_m = elem.get("crowfly_distance_meters")


            if crow_m is None:
                dist_obj = elem.get("distance", {})
                crow_m = dist_obj.get("value")  
            if crow_m is None:

                return None

            total += crow_m / 1000.0
        except Exception:

            return None

    return total


def compare_distances(coords_path):

    local = compute_local_path_distance(coords_path)
    api = compute_api_path_distance(coords_path)

    if api is not None and api > 0:
        accuracy = 100.0 * min(local, api) / max(local, api)
    else:
        accuracy = None

    return {
        "local_km": local,
        "api_km": api,
        "accuracy": accuracy,
    }