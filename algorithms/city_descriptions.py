# algorithms/city_descriptions.py
import json
import os
import time
import requests

# Fichier Description Ville
DESCR_FILE = "./database/descriptions_villes.json"

# API Wikipédia
WIKI_API_BASE = "https://fr.wikipedia.org/api/rest_v1/page/summary/"

if os.path.exists(DESCR_FILE):
    with open(DESCR_FILE, "r", encoding="utf-8") as f:
        CITY_DESCRIPTIONS = json.load(f)
else:
    CITY_DESCRIPTIONS = {}


def _get_summary_from_wiki_url(url: str) -> str | None:
    """
    À partir d'une URL Wikipédia, récupère le résumé officiel.
    Exemple URL:
        https://fr.wikipedia.org/wiki/fr:Ambérieu-en-Bugey
    """
    if not url:
        return None
    title = url.split("/")[-1]        
    title = title.replace("fr:", "") 

    api_url = WIKI_API_BASE + requests.utils.quote(title)
    resp = requests.get(api_url, headers={"User-Agent": "TSP-Project/1.0"})

    if resp.status_code != 200:
        return None

    data = resp.json()
    extract = data.get("extract")
    if not extract:
        return None

    MAX_LEN = 220 

    if len(extract) > MAX_LEN:
        extract = extract[:MAX_LEN - 3] + "..."

    return extract


def get_city_description(name: str, wiki_url: str | None = None) -> str:
    """
    Retourne une description courte de ville.
    """

    if name in CITY_DESCRIPTIONS:
        return CITY_DESCRIPTIONS[name]
    description = None
    if wiki_url:
        description = _get_summary_from_wiki_url(wiki_url)
    if not description:
        description = f"{name} est une commune française utilisée dans notre application de TSP."
    CITY_DESCRIPTIONS[name] = description
    with open(DESCR_FILE, "w", encoding="utf-8") as f:
        json.dump(CITY_DESCRIPTIONS, f, ensure_ascii=False, indent=2)
    time.sleep(0.1)
    return description