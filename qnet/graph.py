import math

import networkx as nx
import numpy as np
import pandas as pd
import scipy.stats

P_STAR = 0.05


def load_weighted_graph(csv_path, source, target, weight):
    data = pd.read_csv(csv_path)
    edges = pd.DataFrame({'source': data[source], 'target': data[target], 'weight': data[weight]})
    return nx.from_pandas_edgelist(edges, edge_attr='weight')


def link_sparsity(G):
    n = G.number_of_nodes()
    return 1 - 2 * G.number_of_edges() / n**2


def connection_strength(G):
    n = G.number_of_nodes()
    nonzero = 2 * G.number_of_edges()
    return (0.5 * nonzero + (n * n - nonzero)) / (n * n)


def effective_costs(G, p_star=P_STAR):
    H = nx.Graph()
    H.add_nodes_from(G.nodes)
    for a, b, p in G.edges(data='weight'):
        if p >= p_star:
            H.add_edge(a, b, cost=-math.log(p))
    return H


def clustering_coefficient(G, node):
    nodes = list(G.neighbors(node)) + [node]
    n = len(nodes)
    if n < 2:
        return np.nan
    return G.subgraph(nodes).number_of_edges() / (n * (n - 1) / 2)


def average_effective_weight(H):
    total, pairs = 0.0, 0
    for _, dists in nx.all_pairs_dijkstra_path_length(H, weight='cost'):
        for d in dists.values():
            total += d
        pairs += len(dists) - 1
    return total / pairs if pairs else np.nan


def critical_parameters(G, p_star=P_STAR):
    H = effective_costs(G, p_star)
    tau = nx.betweenness_centrality(H, weight='cost', normalized=False)
    tau = {v: 2 * t for v, t in tau.items()}
    wbar = average_effective_weight(H)
    df = pd.DataFrame({'tau': pd.Series(tau), 'clustering': pd.Series({v: clustering_coefficient(G, v) for v in G.nodes})})
    return df.assign(wbar=wbar, critical=lambda d: d.tau / (d.clustering * wbar))


def random_graph(n, seed=None, p=0.5):
    G = nx.gnp_random_graph(n, p, seed=seed)
    weights = scipy.stats.truncnorm.rvs(-0.5, 0.5, loc=0.5, scale=1, size=G.number_of_edges(), random_state=seed)
    for (a, b), w in zip(list(G.edges), weights):
        G[a][b]['weight'] = round(float(w), 6)
    G.remove_edges_from([(a, b) for a, b, p_ in G.edges(data='weight') if p_ <= P_STAR])
    return G


def time_varying_graphs(base, w=0.9, k=0.3, steps=4, p_star=P_STAR):
    probs = {(a, b): p for a, b, p in base.edges(data='weight') if p > p_star}
    graphs = []
    for t in range(1, steps + 1):
        G = nx.Graph()
        G.add_nodes_from(base.nodes)
        G.add_weighted_edges_from([(a, b, p) for (a, b), p in probs.items()], weight='weight')
        graphs.append(G)
        probs = {e: w * math.exp(-k * t) * p for e, p in probs.items()}
        probs = {e: p for e, p in probs.items() if p > p_star}
    return graphs
