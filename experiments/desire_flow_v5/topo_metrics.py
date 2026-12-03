"""Topological metrics for the gate sets used in the v5 conditions. Depends only on the graphs.
Q: greedy modularity (undirected, no self-loops). L: mean directed shortest path over reachable ordered pairs.
C: average undirected clustering (no self-loops). CYC: directed simple cycles of length 2-4 (no self-loops)."""
import itertools
import networkx as nx
import networkx.algorithms.community as nxc
import flow8 as F

def metrics_from_edges(edges):
    G = nx.DiGraph(); G.add_nodes_from(range(10))
    G.add_edges_from((i, j) for i, j, _ in edges if i != j)
    U = G.to_undirected()
    comms = nxc.greedy_modularity_communities(U) if U.number_of_edges() else [set(range(10))]
    Q = nxc.modularity(U, comms) if U.number_of_edges() else 0.0
    lengths = []
    for s, d in nx.all_pairs_shortest_path_length(G):
        lengths += [v for t, v in d.items() if t != s]
    L = sum(lengths) / len(lengths) if lengths else float("nan")
    C = nx.average_clustering(U)
    cyc = sum(1 for c in nx.simple_cycles(G, length_bound=4) if len(c) >= 2)
    return {"Q": Q, "L": L, "C": C, "CYC": cyc, "E": G.number_of_edges()}

def topology(cell, seed):
    if cell == "C1": return F._orange_edges()
    if cell == "C5": return F.shuffled_edges(seed)
    if cell == "C7": return F.open_edges()
    if cell == "CC": return F.complete_edges()
    raise ValueError(cell)

if __name__ == "__main__":
    import sys
    s0, s1 = int(sys.argv[1]), int(sys.argv[2])
    for cell in ("C1", "C5", "C7", "CC"):
        vals = [metrics_from_edges(topology(cell, s)) for s in range(s0, s1)]
        mean = {k: sum(v[k] for v in vals) / len(vals) for k in ("Q", "L", "C", "CYC", "E")}
        print(cell, {k: round(v, 3) for k, v in mean.items()})
