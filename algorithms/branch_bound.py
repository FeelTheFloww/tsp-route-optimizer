import heapq


def branch_and_bound(distance_matrix, vertices_names):
     """cet algorithme modélise branch&bound  il prend en entrée une matrice contenant la
     distance entre  chaque sommet ou ville  et une liste contenant le nom
     des villes , elle nous retourne le coût optimal et le chemin optimal """

     n = len(distance_matrix) #on récupére le nombre de ligne de la matrice
     VILLES_INDICES = list(range(n)) # on stocke dans une liste l'indice des villes .

     min_cost = float('inf') # on initialise  à l'infini notre variable min_cost.
     best_path_indices = [] # best_path regroupe les indices des villes du chemin optimal.

     start_index = 0  # Commence toujours par le premier sommet de la liste

     # Calcul de la borne inférieure (LB) initiale en faisant la  somme des arêtes minimales sortant de chaque ville.
     lb_initial = sum(min(dist for i, dist in enumerate(row) if i != j)
                      for j, row in enumerate(distance_matrix))
     initial_path = [start_index]
     initial_visited = {start_index}
     chemin_optimal_noms=""
     pq = [(lb_initial, 0, start_index, initial_visited, initial_path)]
     #pq est une file de priorité qui nous permet de récupérer l'élément avec la plus petite valeur .
     # Lb est variable , elle est recalculée à  chaque passage dans la boucle .  0 represente le coût mais comme on est
     #au premier sommet  le coût est nul . start_index represente l'index actuelle .
     while pq:
         lb, current_cost, u, visited, path = heapq.heappop(pq)
         if lb >= min_cost: #elagage : si cette condition est vérifiée on abandonne cette branche tirée de pq et on prend le deuxiéme meilleur candidat dans pq.
             continue
         # on traite d'abord le cas oû tous les sommets sont visités .
         if len(visited) == n:
             # Tenter de revenir au départ
             cost_to_start = distance_matrix[u][start_index]
             if cost_to_start != float('inf'):
                 total_cost = current_cost + cost_to_start

                 # Mise à jour de l'optimum global
                 if total_cost < min_cost:
                     min_cost = total_cost
                     best_path_indices = path + [start_index]
             continue # ici encore si c'est inf on passe au prochain candidat de pq  .
         for v in VILLES_INDICES:
             if v not in visited:
                 cost_uv = distance_matrix[u][v]
                 if cost_uv != float('inf'):
                     new_cost = current_cost + cost_uv
                     new_visited = visited.union({v})
                     new_path = path + [v]

                     # Calcul de la nouvelle Borne Inférieure (LB) pour le nœud enfant

                     # 1. Calcul du coût restant minimal pour les villes non visitées.
                     min_remaining_cost = 0
                     remaining_nodes = [node for node in VILLES_INDICES if node not in new_visited]

                     for node in remaining_nodes:
                         # Trouver l'arête la plus courte de cette ville  vers une autre ville non visitée
                         # OU vers la ville de départ.
                         min_edge = min(distance_matrix[node][w]
                                        for w in VILLES_INDICES if w not in new_visited or w == start_index)
                         min_remaining_cost += min_edge

                     # 2. La Borne Inférieure totale
                     new_lb = new_cost + min_remaining_cost

                     # Ajouter à la file de priorité si la nouvelle borne est prometteuse
                     if new_lb < min_cost:
                         heapq.heappush(pq, (new_lb, new_cost, v, new_visited, new_path))

             # --- 3. Formatage du Résultat ---
     res_indices = [vertices_names[i] for i in best_path_indices]

     return min_cost, res_indices

# Test


INF = float('inf')
matrix = [
    [INF, 20, 4, 15],
    [8, INF, 12, 5],
    [10, 1, INF, 18],
    [3, 17, 2, INF]
]

# Liste des sommets (villes)
villes = ['Paris', 'Marseille', 'Lyon', 'Bordeaux']

#cost, path = branch_and_bound(matrix, villes)

#print("Résultat de l'Algorithme Branch and Bound")
#print("Villes :", villes)
#print("Coût optimal trouvé :", cost)
#print("Chemin optimal :", path)
