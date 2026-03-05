import random

def weight_path(graph, path) :
    """
    Calcule le poids de la boucle formée par le chemin en entrée
    """
    s= 0
    for i in range(len(path) - 1) :
        s += graph[1][graph[0].index(path[i])][graph[0].index(path[i+1])]         
    s += graph[1][graph[0].index(path[0])][graph[0].index(path[len(path) - 1])]
    return s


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
