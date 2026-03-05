import heapq
import time
import matplotlib.pyplot as plt
import numpy as np
import random
import math
import pandas as pd

def bitmask_set(mask, idx):
    return mask | (1 << idx)
# met idx  dans mask
def bitmask_test(mask, idx):
    return (mask >> idx) & 1
# vérifie si idx est dans mask
def bitmask_count(mask):
    return mask.bit_count()  # Python 3.8+
#compte le nombre d'item  dans mask
def calcule_de_la_borne_inf_initiale(distance_matrix,vertices_names,start_index,end_index):
    if end_index<len(vertices_names)  and  start_index>=0 and start_index<len(vertices_names)  and  end_index>=0  :
        return  sum(min(dist for i, dist in enumerate(row) if i != j)
                     for j, row in enumerate(distance_matrix))
    else :
        return "erreur indices incorrecte"
def expand_node(noeud,end_index, visited, path, current_cost,matrix):
    noeud_enfants=[]
    n=len(matrix)
    for v in range(n):
        if bitmask_test(visited,v)!=True and matrix[noeud][v] != float('inf'):
            if (bitmask_count(visited) < n - 1 and v == end_index):
                continue
            new_cost = current_cost + matrix[noeud][v]
            new_path = path + [v]
            new_visited = bitmask_set(visited, v)
            noeud_enfants.append((v, new_visited, new_path, new_cost))

    return noeud_enfants

def borne_inf(matrix,visited, cost, end_index):

    min_remaining_cost = 0
    remaining_nodes = [node for node in range(len(matrix)) if bitmask_test(visited,node)!=True and node!=end_index ]

    for node in remaining_nodes:
        legal_destinations = {w for w in range(len(matrix)) if bitmask_test(visited,node) or w == end_index}
        min_edge = min(
            matrix[node][w]
            for w in legal_destinations
            if w != node and  matrix[node][w] != float('inf')
        )
        min_remaining_cost += min_edge

    return cost + min_remaining_cost

def pre_etat_final(visited, n):
    if  bitmask_count(visited) == n  :
         return True
    else :
        return False

def branch_and_bound(distance_matrix, vertices_names,start_index,end_index):
     n = len(distance_matrix)
     min_cost = float('inf')
     best_path_indices = []
     lb_initial = calcule_de_la_borne_inf_initiale(distance_matrix,vertices_names,start_index,end_index)
     initial_path = [start_index]
     initial_visited = 1 << start_index
     pq = [(lb_initial, 0, start_index, initial_visited, initial_path)]
     while pq:
         lb, current_cost, u, visited, path = heapq.heappop(pq)
         if lb >= min_cost: #elagage : si cette condition est vérifiée on abandonne cette branche tiré de pq et on prend le deuxiéme meilleur candidat dans pq.
             continue
         # on traite d'abord le cas oû tous les sommets sont visités .

         if (pre_etat_final(visited, n)) :
             if u!=end_index:
                 total_cost= distance_matrix[u][end_index] + current_cost
                 path+=[start_index]
             else :
                total_cost = current_cost

             if total_cost < min_cost:
                 min_cost = total_cost
                 best_path_indices = path
             continue
         noeuds_enfant = expand_node(u,end_index, visited, path, current_cost,distance_matrix)
         for (child, new_vis, new_path, new_cost) in noeuds_enfant:

             new_lb = borne_inf(distance_matrix,new_vis, new_cost, end_index)

             if new_lb < min_cost:
                 heapq.heappush(pq, (new_lb, new_cost, child, new_vis, new_path))
             # --- 3. Formatage du Résultat ---
     chemin_optimal_noms = ' -> '.join(vertices_names[i] for i in best_path_indices)
     return min_cost, chemin_optimal_noms


def distance(v, w):
    phi1 = math.radians(v[0])
    phi2 = math.radians(w[0])
    delta_lambda = math.radians(w[1] - v[1])

    cos_theta = math.sin(phi1) * math.sin(phi2) + math.cos(phi1) * math.cos(phi2) * math.cos(delta_lambda)

    cos_theta = min(1, cos_theta)

    theta = math.acos(cos_theta)

    dist = 6371 * theta / (2 * math.pi)

    return dist
def coordonées_des_communes(df, commune):
    coords = []
    for c in commune:
        subset = df[df['nom_standard'] == c]
        if len(subset) > 0:
            lat, lon = subset.iloc[0][['latitude_mairie','longitude_mairie']]
            coords.append((lat, lon))
        else:
            coords.append((None, None))  # ou lever une erreur
    return coords
def donne_la_matrice(coords, nombre_de_com):
    matrice = np.zeros((nombre_de_com, nombre_de_com), dtype=np.float32)
    for i in range(nombre_de_com):
        for j in range(nombre_de_com):
           if i != j:
               # Appel à la fonction distance JIT-compilée
               matrice[i, j] = distance(coords[i], coords[j])
           else:
               matrice[i, j] = np.inf
    return matrice

# Test


"""INF = float('inf')

matrix = [
    [INF, 12, 23, 34, 45, 21, 32, 26, 27, 19, 11, 25, 17, 38, 29],
    [12, INF, 15, 28, 33, 22, 17, 19, 24, 26, 14, 13, 27, 30, 21],
    [23, 15, INF, 20, 18, 29, 24, 25, 12, 22, 31, 14, 16, 28, 11],
    [34, 28, 20, INF, 27, 33, 19, 35, 21, 30, 18, 31, 32, 22, 29],
    [45, 33, 18, 27, INF, 40, 29, 31, 17, 25, 34, 16, 28, 37, 13],
    [21, 22, 29, 33, 40, INF, 15, 18, 26, 20, 24, 29, 11, 27, 32],
    [32, 17, 24, 19, 29, 15, INF, 23, 27, 18, 22, 26, 20, 14, 30],
    [26, 19, 25, 35, 31, 18, 23, INF, 28, 16, 21, 24, 19, 33, 25],
    [27, 24, 12, 21, 17, 26, 27, 28, INF, 29, 33, 15, 22, 31, 18],
    [19, 26, 22, 30, 25, 20, 18, 16, 29, INF, 27, 23, 24, 17, 32],
    [11, 14, 31, 18, 34, 24, 22, 21, 33, 27, INF, 20, 15, 29, 35],
    [25, 13, 14, 31, 16, 29, 26, 24, 15, 23, 20, INF, 30, 19, 12],
    [17, 27, 16, 32, 28, 11, 20, 19, 22, 24, 15, 30, INF, 18, 33],
    [38, 30, 28, 22, 37, 27, 14, 33, 31, 17, 29, 19, 18, INF, 16],
    [29, 21, 11, 29, 13, 32, 30, 25, 18, 32, 35, 12, 33, 16, INF]
]


# Liste des sommets (villes)
villes = [
    "Paris", "Lyon", "Marseille", "Bordeaux", "Nice",
    "Lille", "Nantes", "Strasbourg", "Toulouse", "Rennes",
    "Dijon", "Grenoble", "Reims", "Tours", "Montpellier"
]
"""

df = pd.read_csv("communes-france-2025.csv",
                 usecols=['nom_standard','latitude_mairie','longitude_mairie'])
df = df[['nom_standard', 'latitude_mairie','longitude_mairie']].dropna()
df['latitude_mairie'] = df['latitude_mairie'].astype('float32')
df['longitude_mairie'] = df['longitude_mairie'].astype('float32')
villes_france=df["nom_standard"].tolist()
villes_france=villes_france[:35000]
nb_iterations = 10   # nombre d’instances par taille j
liste_j = range(3, 3*8+1, 3)   # j = 3, 6, 9, ..., 24

# -----------------------------
# STOCKAGE DES RÉSULTATS
# -----------------------------
resultats = []

# -----------------------------
# BOUCLE PRINCIPALE
# -----------------------------
for j in liste_j:
    print(f"--- Taille {j} villes ---")

    for k in range(nb_iterations):
        # Tirage aléatoire
        print(k)
        commune = random.sample(villes_france, j)

        coord = coordonées_des_communes(df, commune)
        matrice = donne_la_matrice(coord, j).astype('float32')

        start_cpu = time.process_time()
        cost, path = branch_and_bound(matrice, commune, j-1, j-2)
        end_cpu = time.process_time()

        temps = end_cpu - start_cpu

        # Stocker chaque instance
        resultats.append({
            "nb_villes": j,
            "iteration": k+1,
            "temps_cpu": temps,
            "cout_solution": cost,
            "chemin": path,
            "communes": commune
        })

# -----------------------------
# EXPORT CSV
# -----------------------------
df_results = pd.DataFrame(resultats)
df_results.to_csv("resultats_branch_and_bound_optimisé.csv", index=False)
print("Résultats enregistrés dans resultats_branch_and_bound.csv")

# -----------------------------
# CALCUL DES MOYENNES
# -----------------------------
df_moy = df_results.groupby("nb_villes")["temps_cpu"].mean().reset_index()

# -----------------------------
# TRACE DE LA COURBE
# -----------------------------
plt.plot(df_moy["nb_villes"], df_moy["temps_cpu"])
plt.ylabel("Temps CPU moyen (s)")
plt.xlabel("Nombre de villes")
plt.title("Temps CPU moyen en fonction du nombre de villes")
plt.grid(True)
plt.show()
# cette version a permis d'occuper moins de mémoire et un temps d'éxecution plus faible .
# Grace à ces changements :
# Remplacement des set par un bitmask : structures plus légères,
# expansion des nœuds simplifiée, temps d’exécution et mémoire réduits.
# Remplacement de float 32 par float 64.


