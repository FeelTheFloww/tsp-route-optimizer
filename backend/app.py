# app.py
from flask import Flask, request, jsonify, send_from_directory
import csv, json
from algorithms import graph, brute_force, branch_bound, two_opt, genetic
from algorithms.distance_verification import compare_distances
from urllib.parse import unquote
from algorithms.city_descriptions import get_city_description
from CLI.CLI import CLIEngine 
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
engine = CLIEngine()
app = Flask(
    __name__,
    static_folder="frontend",  
    static_url_path=""               
)

#renverra les n villes du csv dans l'autre du filtre choisi
@app.get("/villes")
def get_villes():
    """
    Renvoie une liste de villes avec les descriptions des villes via Wikipédia.
    Paramètres GET :
        - n (int)   : nombre de villes (défaut 20)
        - filter    : "population" ou "alphabetical"
    """
    n = request.args.get("n", default=20, type=int)
    filter_by = request.args.get("filter", default="population")

    n = max(1, min(n, 1000))  # borne [1, 1000]

    rows = []
    with open("./database/communes-france-2025.csv", newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile, delimiter=",", quotechar='"')
        for row in reader:
            row.pop("", None)  
            lat_str = row.get("latitude_centre", "").strip()
            lng_str = row.get("longitude_centre", "").strip()
            if not lat_str or not lng_str:
                continue

            rows.append(row)
    def to_int(v):
        try:
            return int(v)
        except:
            return 0

    if filter_by == "population":
        rows.sort(key=lambda r: to_int(r.get("population", 0)), reverse=True)
    elif filter_by == "alphabetical":
        rows.sort(key=lambda r: r.get("nom_standard", ""))

    rows = rows[:n]

    result = []
    for row in rows:
        name = row["nom_standard"]

        lat_str = row.get("latitude_centre", "").strip()
        lng_str = row.get("longitude_centre", "").strip()

        try:
            lat = float(lat_str)
            lng = float(lng_str)
        except ValueError:
            continue  

        wiki_url = row.get("url_wikipedia", "")

        description = get_city_description(name, wiki_url)

        result.append({
            "name": name,
            "lat": lat,
            "lng": lng,
            "description": description
        })

    res = jsonify(result)
    res.headers.add("Access-Control-Allow-Origin", "*")
    return res, 200

@app.get("/recherche")
def get_recherche():

    city_data = json.loads(request.args.get("cities"))
    indices = city_data[0]
    coords = city_data[1]
    try:
        ind_start = indices.index(int(request.args.get("start")))
    except:
        ind_start = -1
    try:
        ind_end = indices.index(int(request.args.get("end")))
    except:
        ind_end = -1

    alg = request.args.get("alg")

    match alg:
        case "bruteforce":
    
            start = coords[0]

            path = brute_force.brute_force(
                graph.make_graph(coords),
                start,
                start
                )    
            res = [indices[coords.index(p)] for p in path]


        case "branchbound":
            dist, res = branch_bound.branch_and_bound(
                graph.make_graph(coords)[1],
                indices
            )

        case "2opt":
            path = two_opt.two_opt(
                graph.make_graph(coords),
                coords[ind_start if ind_start >= 0 else 0],
                coords[ind_end   if ind_end   >= 0 else -1]
            )
            res = [indices[coords.index(p)] for p in path]

        case "genetic":
            best_path = genetic.genetic(
                graph.make_graph(coords),
                nb_gen=400,
                pop_size=100,
                replacement_ratio=80
            )
            res = [indices[coords.index(p)] for p in best_path]

        case _:
            return "", 400

    if res and res[0] != res[-1]:
        res.append(res[0])

    response = jsonify(res)
    response.headers.add('Access-Control-Allow-Origin', '*')
    return response, 200
@app.get("/verifier_distance")
def verifier_distance():
    try:
        cities_param = request.args.get("cities")
        path_param   = request.args.get("path")

        if not cities_param or not path_param:
            return jsonify({"error": "Paramètres 'cities' ou 'path' manquants."}), 400
        cities_str = unquote(cities_param)
        path_str   = unquote(path_param)

        try:
            city_data = json.loads(cities_str)
        except json.JSONDecodeError as e:
            return jsonify({"error": f"JSON 'cities' invalide : {e}"}), 400

        try:
            path = json.loads(path_str)
        except json.JSONDecodeError as e:
            return jsonify({"error": f"JSON 'path' invalide : {e}"}), 400

        indices = city_data[0]   
        coords  = city_data[1]   

        coords_path = []
        for city_id in path:
            if city_id not in indices:
                return jsonify({"error": f"Ville {city_id} absente de 'indices'."}), 400
            idx_in_array = indices.index(city_id)
            coords_path.append(coords[idx_in_array])
        result = compare_distances(coords_path)

        res = jsonify({
            "local_distance_km": result["local_km"],
            "api_distance_km": result["api_km"],
            "accuracy_percent": result["accuracy"],
            "path": path,
        })
        res.headers.add("Access-Control-Allow-Origin", "*")
        return res, 200

    except Exception as e:
        return jsonify({"error": f"Erreur interne serveur : {e}"}), 500
@app.get("/openapi.yaml")
def openapi_yaml():
    return send_from_directory(".", "openAPI.yaml", mimetype="application/yaml")
def docs():
    return app.send_static_file("docs.html")
@app.post("/cli")
def cli_route():
    data = request.get_json(silent=True) or {}
    command = (data.get("command") or "").strip()

    if not command:
        return jsonify({"output": "", "error": "Commande vide."}), 400

    res = engine.run_command(command)
    status = 200 if not res.get("error") else 400

    response = jsonify(res)
    response.headers.add("Access-Control-Allow-Origin", "*")
    return response, status

if __name__ == "__main__":
    app.run(debug=True)
