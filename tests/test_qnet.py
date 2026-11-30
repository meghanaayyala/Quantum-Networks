import itertools
import math

import networkx as nx
import numpy as np
import pytest

import qnet
from qnet.airports import edge_probability, miles_to_km


def brute_force_tau(H):
    tau = {v: 0.0 for v in H.nodes}
    for s, t in itertools.permutations(H.nodes, 2):
        if not nx.has_path(H, s, t):
            continue
        paths = list(nx.all_shortest_paths(H, s, t, weight='cost'))
        for p in paths:
            for v in p[1:-1]:
                tau[v] += 1 / len(paths)
    return tau


@pytest.mark.parametrize('seed', [0, 1, 2])
def test_brandes_tau_matches_brute_force(seed):
    G = qnet.random_graph(9, seed=seed)
    tau = brute_force_tau(qnet.effective_costs(G))
    df = qnet.critical_parameters(G)
    assert np.allclose(df['tau'].values, [tau[v] for v in df.index])


def test_link_sparsity_of_complete_graph_is_one_over_n():
    assert qnet.link_sparsity(nx.complete_graph(10)) == pytest.approx(1 / 10)


def test_connection_strength_of_empty_graph_is_one():
    G = nx.empty_graph(5)
    assert qnet.connection_strength(G) == pytest.approx(1.0)


def test_effective_costs_drop_edges_below_threshold():
    G = nx.Graph()
    G.add_edge(0, 1, weight=0.5)
    G.add_edge(1, 2, weight=0.01)
    H = qnet.effective_costs(G)
    assert H.has_edge(0, 1) and not H.has_edge(1, 2)
    assert H[0][1]['cost'] == pytest.approx(-math.log(0.5))


def test_clustering_of_triangle_is_one():
    assert qnet.clustering_coefficient(nx.complete_graph(3), 0) == pytest.approx(1.0)


def test_average_effective_weight_on_path_graph():
    G = nx.path_graph(3)
    nx.set_edge_attributes(G, 0.5, 'weight')
    H = qnet.effective_costs(G)
    c = -math.log(0.5)
    expected = (4 * c + 2 * 2 * c) / 6
    assert qnet.average_effective_weight(H) == pytest.approx(expected)


def test_leaf_nodes_have_zero_tau():
    G = nx.star_graph(4)
    nx.set_edge_attributes(G, 0.9, 'weight')
    df = qnet.critical_parameters(G)
    assert df.loc[1, 'tau'] == 0 and df.loc[0, 'tau'] > 0


def test_edge_probability_rule():
    assert edge_probability(10) == pytest.approx(math.exp(-10 / 22))
    assert edge_probability(50) == pytest.approx(0.8)


def test_miles_to_km():
    assert miles_to_km(1) == pytest.approx(1.609344, rel=1e-6)


def test_time_varying_graphs_only_shrink_and_keep_probabilities_above_threshold():
    base = qnet.load_weighted_graph('data/time_varying_base_graph.csv', 'From', 'To', 'Weight')
    graphs = qnet.time_varying_graphs(base, steps=4)
    edges = [set(map(frozenset, G.edges)) for G in graphs]
    assert all(later <= earlier for earlier, later in zip(edges, edges[1:]))
    for G in graphs:
        assert all(p > qnet.P_STAR for _, _, p in G.edges(data='weight'))
