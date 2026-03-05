import math
import csv
from time import process_time

def weight_path(graph, path):
    coords, mat = graph
    s = 0
    for i in range(len(path) - 1):
        u = coords.index(path[i])
        v = coords.index(path[i+1])
        s += mat[u][v]
    return s


def two_opt_improve(graph, path):
    coords, mat = graph

    best = path[:]
    best_weight = weight_path(graph, best)
    improved = True

    while improved:
        improved = False

        for i in range(1, len(best) - 2):
            for k in range(i + 1, len(best) - 1):

                new_path = best[:i] + best[i:k+1][::-1] + best[k+1:]
                new_weight = weight_path(graph, new_path)

                if new_weight < best_weight - 1e-9:
                    best = new_path
                    best_weight = new_weight
                    improved = True
                    break
            if improved:
                break

    return best


def log_2opt_time(n, elapsed_ms):
    try:
        with open("two_opt_benchmark.csv", "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([n, elapsed_ms])
    except Exception:
        pass


def two_opt(graph, start, end):
    coords, _ = graph

    course = [c for c in coords if c != start]
    initial_path = [start] + course + [start]
    t0 = process_time()
    best_path = two_opt_improve(graph, initial_path)
    t1 = process_time()
    elapsed_ms = (t1 - t0) * 1000.0
    log_2opt_time(len(coords), elapsed_ms)

    return best_path
