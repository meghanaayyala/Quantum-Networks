import math

import networkx as nx
import pandas as pd

MILES_TO_KM = 0.62137119


def miles_to_km(miles):
    return miles / MILES_TO_KM


def edge_probability(distance_km):
    return math.exp(-distance_km / 22) if distance_km < 50 else 0.8


def load_airport_graph(edges_csv, nodes_csv, node_key='id'):
    """node_key='id' keeps every airport; node_key='name' merges airports that share a name (as the original notebook did)."""
    routes = pd.read_csv(edges_csv).rename(columns={'~from': 'source', '~to': 'target', 'dist:int': 'miles'})
    routes = routes[routes['miles'].notna()]
    names = pd.read_csv(nodes_csv, usecols=['~id', 'desc:string']).set_index('~id')['desc:string']
    if node_key == 'name':
        routes['source'] = routes['source'].map(names)
        routes['target'] = routes['target'].map(names)
    G = nx.Graph()
    for a, b, miles in routes[['source', 'target', 'miles']].itertuples(index=False):
        km = miles_to_km(miles)
        G.add_edge(a, b, distance_km=km, weight=edge_probability(km))
    if node_key == 'id':
        nx.set_node_attributes(G, {n: names.get(n, str(n)) for n in G.nodes}, 'name')
    return G
