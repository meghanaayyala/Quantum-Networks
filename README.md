# Quantum Networks: Robustness and Critical Nodes

This repository contains the Python code and notebooks I worked on as part of the research behind
[*Practical limitations on robustness and scalability of quantum Internet*](https://doi.org/10.1007/s11128-026-05312-z),
by Abhishek Sadhu, Meghana Ayyala Somayajula, Karol Horodecki and Siddhartha Das, published in *Quantum Information
Processing* in 2026.

The work began during the SRISHTI summer research internship at IIIT Hyderabad in 2022. The paper acknowledges the
internship.

## Background

The paper studies how photon loss, quantum memory decay and imperfect measurements affect the robustness and
scalability of quantum networks.

We modelled these networks as weighted graphs, with processors or stations as nodes and communication links as edges
with success probabilities. The analysis uses graph measures: link sparsity, connection strength, clustering, and a
critical parameter that identifies nodes the network depends on heavily.

These measures were applied to satellite-based entanglement distribution, quantum processor layouts, a global airport
network and a star network. Appendix I also considers how network links change as their probabilities decay over time.

## What is in this repository?

The paper presents the theoretical analysis and results. This repository contains the notebooks and implementation
used to calculate the graph measures on four networks:

1. The global airport network (Section 5.3 of the paper)
2. The 8-node example from Section 4.6
3. A time-varying network based on Appendix I
4. A 48-node IBM processor layout from a separate dataset

The calculations were initially spread across four Google Colab notebooks. The shared graph operations now live in the
`qnet/` package, and the notebooks use that common implementation.

## Experiments

### Airport network

The airport network was built from Kelvin R. Lawrence's air-routes dataset. Each route is an edge, and its success
probability depends on its length: `exp(-L/22)` for routes shorter than 50 km, and `0.8` otherwise. The distances in the
dataset are in miles, so I converted them to kilometres before applying the rule.

Using airport names as node identifiers gives a network of 3,463 airports and 25,482 routes. Its link sparsity is
0.99575, and its connection strength is 0.99787.

The critical parameter ranks airports by how often they occur on shortest paths between other airports, adjusted for
the clustering of their neighbours. Istanbul, Dubai, Anchorage, Beijing Capital, Chicago O'Hare and Los Angeles are
among the highest-ranked airports.

![Ten airports with the highest critical parameter](results/figures/airport_top_critical.png)

The longest route is approximately 15,331 km, while the mean route length is about 1,945 km.

Using airport IDs instead gives 3,476 nodes and 25,488 routes. The six connected components and the six
highest-ranked airports remain the same.

Full rankings are in `results/airport/`.

### 8-node example

I used the 8-node graph from Section 4.6 (Fig. 15) to examine how the critical parameter behaves on a small network.

Node 6 has the highest score (approximately 105), followed by nodes 2 (61) and 4 (36). Node 6 occurs on 26 shortest
paths between other nodes, compared with 18 for node 2 and 12 for node 4.

Nodes 1, 5, 7 and 8 have a score of zero because they do not occur on any of the shortest paths counted by this
measure. For example, although node 5 lies between nodes 3 and 6, the route through node 2 has a lower cost.

![8-node network coloured by critical parameter](results/figures/critical_example.png)

The labels 1 to 8 are node IDs from the input file, not a ranking.

### Time-varying network

For this experiment, link probabilities decay according to `w * exp(-k * t)`. Links with probabilities below 0.05 are
removed at each time step.

Starting from the base graph, the network has 10 links at t = 1, 2 and 3, and 7 at t = 4. Link sparsity increases
from 0.44 to 0.61 over these steps.

![The network at each time step](results/figures/time_varying_graphs.png)

I also reconstructed the edge weights shown in Fig. 37 of the paper and ran the same calculation on those values. This
gives 10, 9, 8 and 7 links at the four time steps.

### IBM processor layout

This experiment uses a 48-node, 52-edge IBM layout from a separate dataset. All edges initially have weight 1.

I varied the link probability from 0.1 to 0.9 and recalculated link sparsity and the critical parameter. Link sparsity
remains at 0.955 throughout the sweep, because no edge falls below the 0.05 removal threshold.

![Sweep over link probability](results/figures/ibm_sweep.png)

The highest critical parameter increases from approximately 80 to 1,750, with node 22 ranking highest throughout. This
increase is largely a consequence of the scoring formula: edge costs are `-log(p)`, which approaches zero as the link
probability approaches 1. The scores are therefore sensitive to the probability used.

## Repository structure

```text
QuantumNetworks/
├── qnet/
│   ├── graph.py
│   └── airports.py
├── notebooks/
├── data/
├── results/
│   ├── figures/
│   └── ...
├── tests/
│   └── test_qnet.py
├── docs/
├── requirements.txt
└── pyproject.toml
```

- `qnet/graph.py`: graph measures, effective edge weights, critical parameter and time-varying graph operations.
- `qnet/airports.py`: airport network loader and edge-probability assignment.
- `notebooks/`: the four network analyses.
- `data/`: input datasets used by the notebooks.
- `results/`: generated CSV files and figures.
- `tests/`: tests for the shared graph functions.
- `docs/`: paper draft.

## Data sources

- `air-routes-latest-edges.csv` and `air-routes-latest-nodes.csv`: Kelvin R. Lawrence's
  [air-routes dataset](https://github.com/krlawrence/graph/tree/main/sample-data), version 0.89. The Neo4j Graph Data
  Science guide that uses it describes it as Apache 2.0 licensed.
- `nodesdata.csv`: the 8-node example from Section 4.6, Fig. 15 of the paper.
- `IBM1008 Data - Sheet1.csv`: the 48-node IBM layout.
- `time_varying_base_graph.csv`: the 6-node base graph reconstructed from the original notebook output.
- `time_varying_fig37.csv`: edge weights transcribed from the four panels of Fig. 37.

## Running the code

The project uses Python 3.11.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
pytest -q tests
```

Run the notebooks from the `notebooks/` directory. Each notebook writes its CSV files and figures to `results/`.

## Cite this article

Sadhu, A., Somayajula, M.A., Horodecki, K. et al. Practical limitations on robustness and scalability of quantum
Internet. *Quantum Inf Process* 25, 351 (2026). https://doi.org/10.1007/s11128-026-05312-z
