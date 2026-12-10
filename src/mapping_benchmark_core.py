"""
Reusable core for the heterogeneous qubit-mapping benchmark.

This module keeps the experiment machinery in one place so new circuit
families, topologies, and calibration sources can be added without
duplicating the benchmark pipeline.
"""

from __future__ import annotations

from typing import Dict, Iterable, Mapping, Sequence, Tuple, Any

import numpy as np
import pandas as pd
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error


# Seed offsets used by the frozen original four-circuit study. These values are
# preserved so extending the workload suite does not alter the original study.
ORIGINAL_CIRCUIT_SEED_OFFSETS = {
    "triangle": 0,
    "pair_spectator": 1_000_000,
    "chain": 2_000_000,
    "repeated_edge": 3_000_000,
}


def generate_error_values(
    n: int,
    mean_error: float,
    cv: float,
    rng: np.random.Generator,
) -> np.ndarray:
    """Generate positive error rates with a target mean and approximate CV."""
    sigma = np.sqrt(np.log(1 + cv**2))
    mu = -0.5 * sigma**2

    values = rng.lognormal(mean=mu, sigma=sigma, size=n)
    values = values / values.mean()
    values = values * mean_error

    return values


def sample_cv(values: Sequence[float]) -> float:
    """Sample coefficient of variation."""
    values = np.asarray(values)
    return float(np.std(values, ddof=1) / np.mean(values))


def build_hardware_profiles(
    num_qubits: int,
    physical_edges: Sequence[Tuple[int, int]],
    heterogeneity: Mapping[str, float],
    base_mean_1q: float,
    base_mean_2q: float,
    base_mean_ro: float,
    profile_base_seeds: Mapping[str, int],
    num_instances: int = 20,
    common_edge_universe: Sequence[Tuple[int, int]] | None = None,
) -> Dict[str, list[dict[str, Any]]]:
    """
    Recreate the same synthetic hardware-generation procedure used
    in the original experiment.
    """
    hardware_profiles: Dict[str, list[dict[str, Any]]] = {}

    for level, cv in heterogeneity.items():
        hardware_profiles[level] = []

        for hardware_id in range(1, num_instances + 1):
            seed = int(profile_base_seeds[level]) + hardware_id
            seed_sequence = np.random.SeedSequence(seed)
            child_seeds = seed_sequence.spawn(3)

            rng_1q = np.random.default_rng(child_seeds[0])
            rng_ro = np.random.default_rng(child_seeds[1])
            rng_2q = np.random.default_rng(child_seeds[2])

            one_q_errors = generate_error_values(
                num_qubits, base_mean_1q, cv, rng_1q
            )
            readout_errors = generate_error_values(
                num_qubits, base_mean_ro, cv, rng_ro
            )
                        # Generate a common underlying 2Q error field when requested.
            # This allows the same physical edge to have the same error
            # across different topology experiments.
            if common_edge_universe is None:
                edge_values = generate_error_values(
                    len(physical_edges),
                    base_mean_2q,
                    cv,
                    rng_2q,
                )

                edge_error_lookup = {
                    tuple(sorted(edge)): float(error_rate)
                    for edge, error_rate in zip(
                        physical_edges,
                        edge_values,
                    )
                }

            else:
                common_edge_values = generate_error_values(
                    len(common_edge_universe),
                    base_mean_2q,
                    cv,
                    rng_2q,
                )

                edge_error_lookup = {
                    tuple(sorted(edge)): float(error_rate)
                    for edge, error_rate in zip(
                        common_edge_universe,
                        common_edge_values,
                    )
                }

            cx_errors: dict[tuple[int, int], float] = {}

            for edge in physical_edges:
                edge_key = tuple(sorted(edge))
                error_rate = edge_error_lookup[edge_key]

                q1, q2 = edge

                cx_errors[(q1, q2)] = error_rate
                cx_errors[(q2, q1)] = error_rate

            realized_2q_values = np.array([
                edge_error_lookup[tuple(sorted(edge))]
                for edge in physical_edges
            ])

            profile = {
                "level": level,
                "hardware_id": hardware_id,
                "seed": seed,
                "one_q_error": {
                    q: float(one_q_errors[q]) for q in range(num_qubits)
                },
                "readout_error": {
                    q: float(readout_errors[q]) for q in range(num_qubits)
                },
                "cx_error": cx_errors,
                "realized_cv_1q": sample_cv(one_q_errors),
                "realized_cv_ro": sample_cv(readout_errors),
                "realized_cv_2q": sample_cv(realized_2q_values),
            }

            hardware_profiles[level].append(profile)

    return hardware_profiles


def build_noise_model(profile: Mapping[str, Any]) -> NoiseModel:
    """Construct an Aer noise model from one hardware profile.

    The synthetic per-qubit 1Q error rate is applied to both H and X gates.
    """
    noise_model = NoiseModel()

    for qubit, error_rate in profile["one_q_error"].items():
        error = depolarizing_error(error_rate, 1)
        noise_model.add_quantum_error(error, ["h", "x"], [qubit])

    for (q1, q2), error_rate in profile["cx_error"].items():
        error = depolarizing_error(error_rate, 2)
        noise_model.add_quantum_error(error, ["cx"], [q1, q2])

    for qubit, error_rate in profile["readout_error"].items():
        matrix = [
            [1 - error_rate, error_rate],
            [error_rate, 1 - error_rate],
        ]
        noise_model.add_readout_error(ReadoutError(matrix), [qubit])

    return noise_model


def build_noise_models(
    hardware_profiles: Mapping[str, Sequence[Mapping[str, Any]]],
) -> Dict[str, list[NoiseModel]]:
    """Build one noise model per synthetic hardware realization."""
    return {
        level: [build_noise_model(profile) for profile in profiles]
        for level, profiles in hardware_profiles.items()
    }


def execution_success(
    counts: Mapping[str, int],
    ideal_bitstrings: Iterable[str],
    shots: int,
) -> float:
    """Fraction of measured shots belonging to the ideal outcome set."""
    return sum(counts.get(bitstring, 0) for bitstring in ideal_bitstrings) / shots


def compile_circuits(
    circuits: Mapping[str, QuantumCircuit],
    mappings: Mapping[str, Sequence[int]],
    coupling_map,
    *,
    basis_gates: Sequence[str] = ("h", "x", "cx"),
    optimization_level: int = 0,
    routing_method: str = "basic",
    seed_transpiler: int = 12345,
):
    """
    Compile every logical circuit under every explicit mapping.

    Returns:
        dict[circuit_name][mapping_name] -> transpiled QuantumCircuit
    """
    compiled = {}

    for circuit_name, circuit in circuits.items():
        compiled[circuit_name] = {}

        for mapping_name, mapping in mappings.items():
            compiled[circuit_name][mapping_name] = transpile(
                circuit,
                coupling_map=coupling_map,
                initial_layout=mapping,
                basis_gates=list(basis_gates),
                optimization_level=optimization_level,
                routing_method=routing_method,
                seed_transpiler=seed_transpiler,
            )

    return compiled


def calculate_noise_exposure(
    circuit: QuantumCircuit,
    profile: Mapping[str, Any],
) -> dict[str, Any]:
    """Sum physical error exposure for the gates in a compiled circuit.

    H and X share the same modeled per-qubit 1Q error rate; CX uses the
    physical-pair error profile; measurements use readout error.
    """
    total_1q_exposure = 0.0
    total_2q_exposure = 0.0
    total_ro_exposure = 0.0

    one_q_count = 0
    h_count = 0
    x_count = 0
    cx_count = 0
    measure_count = 0

    for instruction in circuit.data:
        operation = instruction.operation
        qargs = instruction.qubits

        if operation.name in {"h", "x"}:
            q = circuit.find_bit(qargs[0]).index
            total_1q_exposure += profile["one_q_error"][q]
            one_q_count += 1
            if operation.name == "h":
                h_count += 1
            else:
                x_count += 1

        elif operation.name == "cx":
            q1 = circuit.find_bit(qargs[0]).index
            q2 = circuit.find_bit(qargs[1]).index
            total_2q_exposure += profile["cx_error"][(q1, q2)]
            cx_count += 1

        elif operation.name == "measure":
            q = circuit.find_bit(qargs[0]).index
            total_ro_exposure += profile["readout_error"][q]
            measure_count += 1

    return {
        "total_1q_exposure": total_1q_exposure,
        "total_2q_exposure": total_2q_exposure,
        "total_readout_exposure": total_ro_exposure,
        "mean_1q_error": total_1q_exposure / one_q_count if one_q_count else 0.0,
        "mean_2q_error": total_2q_exposure / cx_count if cx_count else 0.0,
        "mean_readout_error": (
            total_ro_exposure / measure_count if measure_count else 0.0
        ),
        "one_q_count": one_q_count,
        "h_count": h_count,
        "x_count": x_count,
        "cx_count": cx_count,
        "measure_count": measure_count,
    }


def run_experiments(
    circuits: Mapping[str, QuantumCircuit],
    compiled_circuits,
    mappings: Mapping[str, Sequence[int]],
    hardware_profiles,
    noise_models,
    ideal_bitstrings: Mapping[str, Sequence[str]],
    *,
    shots: int = 10000,
    seed_base: int = 100000,
    circuit_seed_offsets: Mapping[str, int] | None = None,
) -> pd.DataFrame:
    """
    Run the full circuit × heterogeneity × hardware × mapping experiment.

    The seed schedule is deterministic and includes circuit identity, so
    extending the circuit set does not require changing the core loop.
    """
    rows = []

    level_order = {level: i for i, level in enumerate(hardware_profiles)}
    circuit_order = {
        name: i for i, name in enumerate(circuits.keys())
    }
    # Preserve the frozen original seed schedule by default. New workloads can
    # supply explicit offsets; otherwise they receive deterministic offsets that
    # do not overlap the original four circuits.
    if circuit_seed_offsets is None:
        CIRCUIT_SEED_OFFSETS = dict(ORIGINAL_CIRCUIT_SEED_OFFSETS)
    else:
        CIRCUIT_SEED_OFFSETS = dict(circuit_seed_offsets)

    next_extension_offset = 4_000_000
    for circuit_name in circuits:
        if circuit_name not in CIRCUIT_SEED_OFFSETS:
            CIRCUIT_SEED_OFFSETS[circuit_name] = next_extension_offset
            next_extension_offset += 1_000_000
    mapping_order = {
        name: i for i, name in enumerate(mappings.keys())
    }

    for circuit_name in circuits:
        logical_cx_count = circuits[circuit_name].count_ops().get("cx", 0)

        for level in hardware_profiles:
            for hardware_index, profile in enumerate(
                hardware_profiles[level], start=1
            ):
                simulator = AerSimulator(
                    noise_model=noise_models[level][hardware_index - 1]
                )

                for mapping_name in mappings:
                    circuit = compiled_circuits[circuit_name][mapping_name]

                    simulator_seed = (
                        seed_base
                       + CIRCUIT_SEED_OFFSETS[circuit_name]
                       + level_order[level] * 10_000
                       + hardware_index * 100
                       + mapping_order[mapping_name]
                    )

                    result = simulator.run(
                        circuit,
                        shots=shots,
                        seed_simulator=simulator_seed,
                    ).result()

                    counts = result.get_counts()
                    success = execution_success(
                        counts,
                        ideal_bitstrings[circuit_name],
                        shots,
                    )

                    ops = circuit.count_ops()

                    rows.append(
                        {
                            "circuit": circuit_name,
                            "heterogeneity": level,
                            "hardware_id": hardware_index,
                            "hardware_seed": profile["seed"],
                            "mapping": mapping_name,
                            "logical_cx_count": logical_cx_count,
                            "cx_count": ops.get("cx", 0),
                            "h_count": ops.get("h", 0),
                            "x_count": ops.get("x", 0),
                            "depth": circuit.depth(),
                            "success_probability": success,
                            "realized_cv_1q": profile["realized_cv_1q"],
                            "realized_cv_ro": profile["realized_cv_ro"],
                            "realized_cv_2q": profile["realized_cv_2q"],
                        }
                    )

    return pd.DataFrame(rows)


def build_exposure_dataframe(
    circuits: Mapping[str, QuantumCircuit],
    compiled_circuits,
    mappings: Mapping[str, Sequence[int]],
    hardware_profiles,
) -> pd.DataFrame:
    """Calculate physical error exposure for every compiled experiment."""
    rows = []

    for circuit_name in circuits:
        for level in hardware_profiles:
            for hardware_index, profile in enumerate(
                hardware_profiles[level], start=1
            ):
                for mapping_name in mappings:
                    circuit = compiled_circuits[circuit_name][mapping_name]
                    exposure = calculate_noise_exposure(circuit, profile)

                    rows.append(
                        {
                            "circuit": circuit_name,
                            "heterogeneity": level,
                            "hardware_id": hardware_index,
                            "mapping": mapping_name,
                            **exposure,
                        }
                    )

    return pd.DataFrame(rows)