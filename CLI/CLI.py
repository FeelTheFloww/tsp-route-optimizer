import os
import sys
import csv
import json
import math
import random
import cmd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from algorithms import graph, brute_force, branch_bound, two_opt, genetic  

CSV_PATH = os.path.join(BASE_DIR, "database", "communes-france-2025.csv")


def distance_km(a, b):
    R = 6370.0
    lat1, lon1 = math.radians(a[0]), math.radians(a[1])
    lat2, lon2 = math.radians(b[0]), math.radians(b[1])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    s = (math.sin(dlat/2)**2 +
         math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2)
    return 2 * R * math.atan2(math.sqrt(s), math.sqrt(1-s))


def load_communes_by_names(names):
    target = {n.lower() for n in names}
    result = []

    with open(CSV_PATH, newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile, delimiter=",", quotechar='"')
        for row in reader:
            nom = row.get("nom_standard", "").strip()
            if nom.lower() in target:
                lat_str = row.get("latitude_centre", "").strip()
                lng_str = row.get("longitude_centre", "").strip()
                if not lat_str or not lng_str:
                    continue
                try:
                    lat = float(lat_str)
                    lng = float(lng_str)
                except ValueError:
                    continue

                result.append({"name": nom, "lat": lat, "lng": lng})
                target.remove(nom.lower())
                if not target:
                    break
    return result


class CLIEngine:
    def run_command(self, command: str) -> dict:
        """
        Prend une string de commande, renvoie un dict :
        { "output": str|None, "error": str|None }
        """
        cmd = (command or "").strip()
        if not cmd:
            return {"output": "", "error": "Commande vide."}

        if cmd == "help":
            help_text = (
                "Commandes disponibles :\n"
                "  help\n"
                "      Affiche cette aide.\n"
                "\n"
                "  list-villes\n"
                "      Affiche les 20 plus grandes communes (par population).\n"
                "\n"
                "  bruteforce([\"Ville1\", \"Ville2\", ...])\n"
                "      Calcule le plus court cycle passant par les villes\n"
                "      avec l'algorithme exact Brute-Force.\n"
                "\n"
                "  branchbound([\"Ville1\", \"Ville2\", ...])\n"
                "      Calcule un cycle court avec l'algorithme Branch & Bound.\n"
                "\n"
                "  twoopt([\"Ville1\", \"Ville2\", ...])\n"
                "      Améliore un chemin avec l'heuristique 2-Opt.\n"
                "\n"
                "  genetic([\"Ville1\", \"Ville2\", ...])\n"
                "      Cherche un bon cycle avec un algorithme génétique.\n"
            )
            return {"output": help_text, "error": None}

        if cmd == "list-villes":
            try:
                rows = []
                with open(CSV_PATH, newline="", encoding="utf-8") as csvfile:
                    reader = csv.DictReader(csvfile, delimiter=",", quotechar='"')

                    def to_int(v):
                        try:
                            return int(v)
                        except Exception:
                            return 0

                    for row in reader:
                        rows.append(row)

                    rows.sort(key=lambda r: to_int(r.get("population", 0)), reverse=True)
                    rows = rows[:20]

                names = []
                for row in rows:
                    nom = row.get("nom_standard", "").strip()
                    if nom:
                        names.append(nom)

                output = "Villes (top 20 par population) :\n"
                for i, name in enumerate(names, start=1):
                    output += f"  {i}. {name}\n"

                return {"output": output, "error": None}
            except Exception as e:
                return {"output": "", "error": f"Erreur CSV : {e}"}

        if cmd.startswith("bruteforce(") and cmd.endswith(")"):
            inner = cmd[len("bruteforce("):-1].strip()
            try:
                names = json.loads(inner)
                if not isinstance(names, list) or not all(isinstance(n, str) for n in names):
                    raise ValueError("bruteforce attend une liste de noms de villes.")
            except Exception as e:
                return {
                    "output": "",
                    "error": f"Erreur de parsing des villes : {e}"
                }

            communes = load_communes_by_names(names)
            if len(communes) < 2:
                return {
                    "output": "",
                    "error": "Impossible de construire le trajet : au moins 2 villes valides sont nécessaires."
                }

            coords = [[c["lat"], c["lng"]] for c in communes]
            g = graph.make_graph(coords)
            start = coords[0]

            path_coords = brute_force.brute_force(g, start, start)
            ordered_indices = [coords.index(p) for p in path_coords]
            ordered_names = [communes[i]["name"] for i in ordered_indices]

            total_dist = 0.0
            for i in range(len(path_coords) - 1):
                total_dist += distance_km(path_coords[i], path_coords[i+1])

            output = "Résultat Brute-Force :\n"
            output += "  " + " -> ".join(ordered_names) + "\n"
            output += f"Distance totale  : {total_dist:.2f} km\n"

            return {"output": output, "error": None}
        return {
            "output": "",
            "error": f"Commande inconnue : {cmd}. Tape 'help' pour la liste."
        }


class CLIShell(cmd.Cmd):
    prompt = ">> "
    intro = 'Tape une commande (help, list-villes, bruteforce([...])) ou "quit" pour sortir.'

    def __init__(self):
        super().__init__()
        self.engine = CLIEngine()

    def default(self, line: str):
        res = self.engine.run_command(line)
        if res.get("error"):
            print("[erreur]", res["error"])
        if res.get("output"):
            print(res["output"])

    def do_quit(self, arg):
        """Quitter le CLI."""
        return True

    def do_exit(self, arg):
        """Alias de quit."""
        return True


if __name__ == "__main__":
    CLIShell().cmdloop()
