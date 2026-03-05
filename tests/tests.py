import math
import time
import random
import json

def weight_path(graph, path) :
    """
    Calcule le poids de la boucle formée par le chemin en entrée
    """
    s= 0
    for i in range(len(path) - 1) :
        s += graph[1][graph[0].index(path[i])][graph[0].index(path[i+1])]         #on ajoute le poids correspondant dans la matrice d'adjacence à chaque fois
    s += graph[1][graph[0].index(path[0])][graph[0].index(path[len(path) - 1])]
    return s

# prends des points sous la forme de couple (latitude,longitude)
def distance(v, w):

    phi1 = math.radians(v[0])
    phi2 = math.radians(w[0])
    delta_lambda = math.radians(w[1] - v[1])
    
    cos_theta = math.sin(phi1) * math.sin(phi2) + math.cos(phi1) * math.cos(phi2) * math.cos(delta_lambda)
    
    cos_theta = min(1, cos_theta)
    
    theta = math.acos(cos_theta)

    dist = 6371*theta
    
    return dist


def make_graph(coord_list):
    mat = []
    for i in coord_list:
        row = []
        for j in coord_list:
            row.append(distance(i,j))
        mat.append(row)
    graph = (coord_list, mat)
    return graph


def depth_first_search(graph, current, end, course, path, tot_weight) :
    if course == [] :
        final_path = path.copy()
        final_path.append(current)
        final_path.append(end)
        return (tot_weight + graph[1][graph[0].index(current)][graph[0].index(end)], final_path)
    min_w = (math.inf, [])
    
    for v in course :
        w = depth_first_search(graph, v, end, [x for x in course if x != v], path + [current], tot_weight+graph[1][graph[0].index(current)][graph[0].index(v)])
        if w[0] < min_w[0] :
            min_w = w
    return min_w


def brute_force(graph, start, end) :
    course = graph[0].copy()
    course.remove(start)
    if end in course :
        course.remove(end)
    path = depth_first_search(graph, start, end, course, [], 0)[1]

    return path

# mesures = []
# coord = []

# for i in range(13):
#     coord.append((random.randint(0, 359),random.randint(0, 359)))
#     graph = make_graph(coord)
#     start = time.process_time()
#     brute_force(graph, graph[0][0], graph[0][0])
#     end = time.process_time()
#     mesures.append(end-start)
#     print("\nAlgorithme executé en ")
#     print(end-start)

# with open("tests/results.json", "w", encoding="utf-8") as f:
#     json.dump(mesures, f, ensure_ascii=False)


def genetic(graph, nb_gen, pop_size, replacement_ratio) :
    """
    Fait une approche statistique du problème du voyageur de commerce par algorithme génétique.

    Args:
        graph (((float, float) list, float list list)) : Le graphe d'entrée des villes que l'on veut parcourir. Le graphe doit avoir au moins 2 sommets
        nb_gen (int) : Le nombre de génération de l'algorithme
        pop_size (int) : Le nombre de chemin existant à chaque génération
        replacement_ratio (int) : la part d'individu qui se font remplacer à chaque génération, compris entre 1 et 100 inclus
    
    Returns:
        path ((float, float) list) : Le plus court chemin trouvé
    """

    # Initialisation

    n = len(graph[0])
    
    pop = []
    fitness = []

    for i in range(pop_size):
        path = graph[0].copy()
        random.shuffle(path)
        pop.append(path)
        fitness.append(1/weight_path(graph, path))
    
    replace_size = int(pop_size * replacement_ratio/100)
    pairs = [(s, l) for s in range(n) for l in range(s+1, n)]

    # Boucle de sélection 
    for i in range(nb_gen):
        for j in range(replace_size):

            # Croisement

            parents = random.choices(pop[0:(pop_size-j)], weights=fitness, k = 2)
            s, l = random.choice(pairs)
            segment = parents[0][s:l+1]
            child = parents[0].copy()
            p = (l+1) % n
            for city in parents[1] :
                if city not in segment:
                    child[p] = city
                    p = (p+1) % n

            
            # Mutation

            s, l = random.choice(pairs)
            child[s:(l+1)] = reversed(child[s:(l+1)])


            # Remplacement

            index_min = min(range(len(fitness)), key=fitness.__getitem__)
            del fitness[index_min]
            del pop[index_min]
            pop.append(child)


        # Calcul du fitness

        fitness = []

        for i in range(pop_size):
            fitness.append(1/weight_path(graph, pop[i]))

    index_max = max(range(len(fitness)), key=fitness.__getitem__)

    return pop[index_max]







# branch&bound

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
def calcule_de_la_borne_inf_initiale(distance_matrix,start_index,end_index):
    if end_index<len(distance_matrix)  and  start_index>=0 and start_index<len(distance_matrix)  and  end_index>=0  :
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

def branch_and_bound(distance_matrix,coord ,start_index,end_index):
     n = len(distance_matrix)
     min_cost = float('inf')
     best_path_indices = []
     lb_initial = calcule_de_la_borne_inf_initiale(distance_matrix,start_index,end_index)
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

     return min_cost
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

j=25
commune = random.sample(villes_france, j)

coord = coordonées_des_communes(df, commune)
matrice = donne_la_matrice(coord, j).astype('float32')
cost=branch_and_bound(matrice,coord,0,0)






mesures = []
# coord = []

# for i in range(30):
#     coord.append((random.randint(0, 359),random.randint(0, 359)))

# graph = make_graph(coord)
graph2 = make_graph(coord)

# print(f"branch_and_bound = {cost}")
# print(f"brut_force = {weight_path(graph2, brute_force(graph2, coord[0], coord[0]))}")
# print("Poids du chemin :")
# print(min_weight)
for i in range(1,201) :
    row = []
    for j in range(1,51) :
        path = genetic(graph2, i, j, 80)
        accuracy = min(1, cost/weight_path(graph2, path))
        row.append(accuracy)
    print(i)
    mesures.append(row)

mesures = np.ndarray.tolist(np.float64(mesures))

with open("tests/results.json", "w", encoding="utf-8") as f:
    json.dump(mesures, f, ensure_ascii=False)