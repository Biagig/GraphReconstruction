import random
import networkx as nx
import numpy as np
import time

# ----------------------------
# Utility functions
# ----------------------------
def unique_graphs(graph_list):
    """
    Remove graphs that are equivalent up to vertex relabeling.
    NOTE: Looks like it sometimes fails on highly connected graphs for some reason
    """
    unique = []
    for g in graph_list:
        G_nx = nx.from_numpy_array(np.array(G, dtype=int))
        if not any(nx.is_isomorphic(G_nx, nx.from_numpy_array(np.array(G, dtype=int))) for h in unique):
            unique.append(g)
    return unique

def random_graph(n, p=0.5):
    """Generate a random symmetric adjacency matrix as tuple-of-tuples."""
    G = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i+1, n):
            if random.random() < p:
                G[i][j] = 1
                G[j][i] = 1
    return tuple(tuple(row) for row in G)

def random_connected_graph(n, p=0.5):
    """
    Generate a random symmetric adjacency matrix as tuple-of-tuples, with simple chain to ensure connectedness
    """
    G = [[0] * n for _ in range(n)]

    # Simple chain
    for i in range(n - 1):
        G[i][i + 1] = 1
        G[i + 1][i] = 1

    # Add random edges
    for i in range(n):
        for j in range(i + 2, n):
            if random.random() < p:
                G[i][j] = 1
                G[j][i] = 1

    return tuple(tuple(row) for row in G)

def random_vertex_permutation(G):
    n = len(G)
    perm = list(range(n))
    random.shuffle(perm)
    return tuple(tuple(G[perm[i]][perm[j]] for j in range(n)) for i in range(n))

def remove_vertex(G, i):
    return tuple(tuple(row[j] for j in range(len(G)) if j != i) for k, row in enumerate(G) if k != i)

def build_deck(G):
    return [remove_vertex(G, i) for i in range(len(G))]

def count_edges(G):
    n = len(G)
    return sum(G[i][j] for i in range(n) for j in range(i+1, n))

# ----------------------------
# Reconstruction from deck
# ----------------------------
def reconstruct_graph_from_deck(d):
    n = len(d)
    assert all(len(sub) == n-1 for sub in d), "Invalid deck shape"

    total_edges = sum(count_edges(sub) for sub in d)
    assert total_edges % (n-2) == 0, "Invalid deck edges"
    e = total_edges // (n-2)

    # Initialize rank 2 subgraphs and match them between rank 1 deck members
    sub_decks = [build_deck(sub) for sub in d]
    intersections = {}
    for i in range(n):
        for j in range(i+1, n):
            intersections[(i,j)] = set(sub_decks[i]) & set(sub_decks[j])

    G = [[0]*n for _ in range(n)]
    seen = set()

    def construct_graph(G, i=0, j=1):
        if i == n-1:
            G_tuple = tuple(tuple(row) for row in G)
            if G_tuple in seen:
                return []
            seen.add(G_tuple)
            return [G_tuple]

        intersect = intersections[(i,j)]
        if not intersect:
            return []

        reconstructed_graphs = []
        for subG in intersect:
            k_val = e + count_edges(subG) - count_edges(d[i]) - count_edges(d[j])
            if k_val not in [0, 1]:
                continue
            if k_val == 1:
                G[i][j] = G[j][i] = 1

            # Copy sub-decks and intersections
            new_sub_deck = [sd.copy() for sd in sub_decks]
            new_intersections = {key: value.copy() for key, value in intersections.items()}

            new_sub_deck[i].remove(subG)
            new_sub_deck[j].remove(subG)
            for (k_idx,l_idx), inters in new_intersections.items():
                if k_idx==i or l_idx==i:
                    new_intersections[(k_idx,l_idx)] &= set(new_sub_deck[i])
                if k_idx==j or l_idx==j:
                    new_intersections[(k_idx,l_idx)] &= set(new_sub_deck[j])

            new_i, new_j = i, j+1
            if new_j == n:
                new_i += 1
                new_j = new_i + 1

            reconstructed_graphs += construct_graph(G, i=new_i, j=new_j)
            G[i][j] = G[j][i] = 0

        return reconstructed_graphs

    rec = construct_graph(G)
    print(f"{len(rec)} solutions before isomorphism check")
    rec = unique_graphs(rec)
    print(f"{len(rec)} solutions after isomorphism check")
    return rec


if __name__ == "__main__":
    G = random_connected_graph(10, 0.5)
    print(np.array(G))
    d = build_deck(random_vertex_permutation(G))
    G_rec = reconstruct_graph_from_deck(d)
    # print(np.array(G_rec[0]))
    print(nx.is_isomorphic(nx.from_numpy_array(np.array(G_rec[0], dtype=int)),
                           nx.from_numpy_array(np.array(G, dtype=int))))
