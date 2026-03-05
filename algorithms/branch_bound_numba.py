import heapq
import time
import matplotlib.pyplot as plt
import numba
import numpy as np
import random
import math
import pandas as pd
@numba.njit(cache=True)
def bitmask_set(mask, idx):
    return mask | (1 << idx)

@numba.njit(cache=True)
def bitmask_test(mask, idx):
    return (mask >> idx) & 1

@numba.njit(cache=True)
def bitmask_count(mask):
    c = 0
    while mask > 0:
        c += mask & 1
        mask >>= 1
    return c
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
     lb_initial = calcule_de_la_borne_inf_initiale(distance_matrix)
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

@numba.njit(cache=True)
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
@numba.njit(cache=True)
def calcule_de_la_borne_inf_initiale(distance_matrix):
    n = distance_matrix.shape[0]
    total_min_out_edge = 0.0
    for j in range(n):

        min_dist = np.min(distance_matrix[j, :])
        if min_dist == np.inf:
            return np.inf # Problème de connexion
        total_min_out_edge += min_dist
    return total_min_out_edge
@numba.njit(cache=True)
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
N_WARMUP = 3
print(f"Démarrage de la compilation Numba (Warm-up) pour {N_WARMUP} villes...")
df = pd.read_csv("communes-france-2025.csv",
                 usecols=['nom_standard','latitude_mairie','longitude_mairie'])
df = df[['nom_standard', 'latitude_mairie','longitude_mairie']].dropna()
df['latitude_mairie'] = df['latitude_mairie'].astype('float32')
df['longitude_mairie'] = df['longitude_mairie'].astype('float32')
villes_france=df["nom_standard"].tolist()
villes_france=villes_france[:35000]
try:
    # 1. Préparation des données minimales
    commune_warmup = random.sample(villes_france, N_WARMUP)
    coord_warmup = coordonées_des_communes(df, commune_warmup)
    matrice_warmup = donne_la_matrice(coord_warmup, N_WARMUP)

    # 2. Exécution de l'algorithme (le temps de compilation est ici)
    # L'appel à branch_and_bound_optimized garantit que toutes les fonctions Numba sont compilées.
    _ = branch_and_bound(matrice_warmup, commune_warmup, N_WARMUP - 1, N_WARMUP - 2)

    print("Compilation Numba terminée. Les mesures seront désormais pures.")
except Exception as e:
    print(f"Erreur durant le warm-up Numba : {e}. Le script va continuer, mais le premier temps sera biaisé.")
    pass  # Continue même si le warm-up échoue
# dans la partie au dessus je compile le code comme ça numba utilisera le code compilé directe et
# donc la temps d'execution de la premiére échantillon ne sera pas compromise .
nb_iterations = 5    # nombre d’instances par taille j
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
df_results.to_csv("resultats_branch_and_bound.csv", index=False)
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
#Numba accélère fortement l’exécution de l’algorithme.
#mais La version numba n'est pas compatible la fonction branch&bound avec heapq . De ce fait on paie le cout de transition de numba et en retour
# numba n'accélére que de petit calcul ainsi cette version deviens moins efficace que la version optimisée.
# En plus avec numba le temps de compilation augmentait artificiellement le temps mesuré pour le premier échantillon.
#La solution a été d’appeler la fonction deux fois pour N = 3, et de ne commencer à enregistrer les mesures qu’à partir du deuxième appel.
# Mais avec numba on a été obligé de modifier notre algorithme de ce fait on a plus l'algorithme original
# Numba fonctionne mal avec :

# les dictionnaires

# les listes dynamiques

# les objets Python complexes

# les appels récursifs

# les types mixtes (float + int + objets)

# les structures Python comme heapq
# Donc ce qui a permis de l'appeler c'est qu'on a mis notre fonction en sous fonctions et d'appeler sur celles avec lesquelles numba est compatible.