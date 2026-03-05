import math

def weight_path(graph, path) :
    s= 0
    for i in range(len(path) - 1) :
        s+=graph[1][graph[0].index(path[i])][graph[0].index(path[i+1])]       
    return s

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