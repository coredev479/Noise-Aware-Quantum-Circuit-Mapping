"""
Eight-qubit physical topologies and candidate mappings for the
extended workload generalization experiment.

Design rule:
- Physical hardware has 8 qubits: 0..7.
- Extended workloads use 4 or 6 logical qubits.
- Therefore at least 2 physical qubits remain unused in every case.

This module is intentionally separate from the frozen 6-qubit topology
module used by the original experiment.
"""

from __future__ import annotations

from itertools import combinations
from typing import Any, Dict, Sequence, Tuple

import numpy as np


Topology = Dict[str, Any]


def get_topologies() -> Dict[str, Topology]:
    """Return four 8-qubit physical topologies."""
    return {
        "line_8": {
            "name": "line_8",
            "num_qubits": 8,
            "edges": [
                (0, 1), (1, 2), (2, 3), (3, 4),
                (4, 5), (5, 6), (6, 7),
            ],
        },
        "ring_8": {
            "name": "ring_8",
            "num_qubits": 8,
            "edges": [
                (0, 1), (1, 2), (2, 3), (3, 4),
                (4, 5), (5, 6), (6, 7), (7, 0),
            ],
        },
        "grid_2x4": {
            "name": "grid_2x4",
            "num_qubits": 8,
            "edges": [
                (0, 1), (1, 2), (2, 3),
                (4, 5), (5, 6), (6, 7),
                (0, 4), (1, 5), (2, 6), (3, 7),
            ],
        },
        "star_8": {
            "name": "star_8",
            "num_qubits": 8,
            "edges": [
                (0, 1), (0, 2), (0, 3), (0, 4),
                (0, 5), (0, 6), (0, 7),
            ],
        },
    }


def shortest_path_distances(
    num_qubits: int,
    edges: Sequence[Tuple[int, int]],
) -> np.ndarray:
    """All-pairs shortest-path distances for an undirected topology."""
    adjacency = {q: [] for q in range(num_qubits)}

    for u, v in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)

    distances = np.full((num_qubits, num_qubits), np.inf)
    np.fill_diagonal(distances, 0.0)

    for source in range(num_qubits):
        queue = [source]
        head = 0

        while head < len(queue):
            u = queue[head]
            head += 1

            for v in adjacency[u]:
                if np.isinf(distances[source, v]):
                    distances[source, v] = distances[source, u] + 1
                    queue.append(v)

    return distances


def mapping_metrics(
    mapping: Sequence[int],
    num_physical_qubits: int,
    edges: Sequence[Tuple[int, int]],
) -> Dict[str, float]:
    """Compute structural metrics for a mapping of arbitrary logical size."""
    mapping = list(mapping)

    if not 1 <= len(mapping) <= num_physical_qubits:
        raise ValueError("Invalid mapping size.")

    if len(set(mapping)) != len(mapping):
        raise ValueError("Mapping contains duplicate physical qubits.")

    distances = shortest_path_distances(num_physical_qubits, edges)

    pair_distances = [
        float(distances[u, v])
        for u, v in combinations(mapping, 2)
    ]

    undirected_edges = {tuple(sorted(edge)) for edge in edges}
    induced_edges = sum(
        tuple(sorted((u, v))) in undirected_edges
        for u, v in combinations(mapping, 2)
    )

    return {
        "mean_pair_distance": float(np.mean(pair_distances)),
        "max_pair_distance": float(np.max(pair_distances)),
        "induced_edge_count": int(induced_edges),
    }


# Five deterministic candidate layouts for each supported logical size.
# The candidates intentionally span compact, central, spread, boundary,
# and (for star) center-excluding placements.
MAPPINGS = {
    "line_8": {
        4: {
            "M1_compact_A": [0, 1, 2, 3],
            "M2_compact_B": [4, 5, 6, 7],
            "M3_center": [2, 3, 4, 5],
            "M4_spread_A": [0, 2, 4, 6],
            "M5_spread_B": [0, 1, 6, 7],
        },
        6: {
            "M1_compact_A": [0, 1, 2, 3, 4, 5],
            "M2_compact_B": [2, 3, 4, 5, 6, 7],
            "M3_center": [1, 2, 3, 4, 5, 6],
            "M4_spread_A": [0, 2, 4, 5, 6, 7],
            "M5_spread_B": [0, 1, 3, 5, 6, 7],
        },
    },
    "ring_8": {
        4: {
            "M1_compact_A": [0, 1, 2, 3],
            "M2_compact_B": [2, 3, 4, 5],
            "M3_compact_C": [4, 5, 6, 7],
            "M4_spread_A": [0, 2, 4, 6],
            "M5_spread_B": [0, 1, 3, 6],
        },
        6: {
            "M1_compact_A": [0, 1, 2, 3, 4, 5],
            "M2_compact_B": [2, 3, 4, 5, 6, 7],
            "M3_compact_C": [4, 5, 6, 7, 0, 1],
            "M4_spread_A": [0, 2, 4, 6, 1, 3],
            "M5_spread_B": [0, 1, 3, 4, 6, 7],
        },
    },
    "grid_2x4": {
        4: {
            "M1_compact_A": [0, 1, 4, 5],
            "M2_compact_B": [1, 2, 5, 6],
            "M3_compact_C": [2, 3, 6, 7],
            "M4_spread_A": [0, 1, 2, 4],
            "M5_spread_B": [0, 2, 5, 7],
        },
        6: {
            "M1_compact_A": [0, 1, 2, 4, 5, 6],
            "M2_compact_B": [1, 2, 3, 5, 6, 7],
            "M3_compact_C": [0, 1, 4, 5, 6, 7],
            "M4_spread_A": [0, 2, 3, 5, 6, 7],
            "M5_spread_B": [0, 1, 3, 4, 6, 7],
        },
    },
    "star_8": {
        4: {
            "M1_centered_A": [0, 1, 2, 3],
            "M2_centered_B": [0, 4, 5, 6],
            "M3_centered_C": [0, 2, 4, 6],
            "M4_no_center_A": [1, 2, 3, 4],
            "M5_no_center_B": [1, 3, 5, 7],
        },
        6: {
            "M1_centered_A": [0, 1, 2, 3, 4, 5],
            "M2_centered_B": [0, 2, 3, 4, 5, 6],
            "M3_centered_C": [0, 3, 4, 5, 6, 7],
            "M4_no_center_A": [1, 2, 3, 4, 5, 6],
            "M5_no_center_B": [1, 3, 5, 7, 2, 4],
        },
    },
}


def get_topology_mappings(
    topology_name: str,
    logical_qubits: int,
) -> Dict[str, Sequence[int]]:
    """Return five candidate mappings for a supported logical size."""
    if topology_name not in MAPPINGS:
        raise ValueError(f"Unknown topology: {topology_name}")

    if logical_qubits not in MAPPINGS[topology_name]:
        raise ValueError(
            f"Unsupported logical size {logical_qubits} for {topology_name}."
        )

    return MAPPINGS[topology_name][logical_qubits]


def _mapping_role(mapping_name: str) -> str:
    """Assign a stable semantic role to a candidate mapping."""
    if mapping_name.startswith("M1") or mapping_name.startswith("M2") or mapping_name.startswith("M3"):
        if "centered" in mapping_name:
            return "centered"
        return "compact"
    if mapping_name.startswith("M4") or mapping_name.startswith("M5"):
        if "no_center" in mapping_name:
            return "center_excluding"
        return "spread"
    return "candidate"


def mapping_metadata(
    topology_name: str,
    logical_qubits: int,
) -> list[dict[str, Any]]:
    """Return candidate mappings with unique identity and structural metrics.

    ``mapping`` is the human-readable candidate label. ``mapping_uid`` is the
    unique identity used in datasets and remains unambiguous when the same
    candidate label occurs for different logical sizes or topologies.
    """
    topology = get_topologies()[topology_name]
    mappings = get_topology_mappings(topology_name, logical_qubits)
    rows = []

    for mapping_name, mapping in mappings.items():
        physical_qubits = tuple(mapping)
        unused = tuple(
            q for q in range(topology["num_qubits"])
            if q not in physical_qubits
        )
        metrics = mapping_metrics(
            mapping,
            topology["num_qubits"],
            topology["edges"],
        )

        mapping_uid = (
            f"{topology_name}__{logical_qubits}q__{mapping_name}"
        )

        rows.append({
            "mapping_uid": mapping_uid,
            "topology": topology_name,
            "logical_qubits": logical_qubits,
            "mapping": mapping_name,
            "mapping_role": _mapping_role(mapping_name),
            "physical_qubits": physical_qubits,
            "unused_physical_qubits": unused,
            "free_physical_qubit_count": len(unused),
            **metrics,
        })

    return rows