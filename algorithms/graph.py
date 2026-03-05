import math

# prends des points sous la forme de couple (latitude,longitude)
def distance(v, w):

    phi1 = math.radians(v[0])
    phi2 = math.radians(w[0])
    delta_lambda = math.radians(w[1] - v[1])
    
    cos_theta = math.sin(phi1) * math.sin(phi2) + math.cos(phi1) * math.cos(phi2) * math.cos(delta_lambda)
    
    cos_theta = min(1, cos_theta)
    
    theta = math.acos(cos_theta)

    dist = 6371*theta/(2*math.pi)
    
    return dist


def make_graph(coord_list):
    mat = []
    for i, v in enumerate(coord_list):
        mat.append([])
        for w in coord_list:
            mat[i].append(distance(v,w))
    graph = (coord_list, mat)
    return graph