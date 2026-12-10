"""
Extended workload suite for the 8-physical-qubit generalization study.

The suite contains six workload families at two logical sizes (4 and 6
qubits), giving 12 new circuits.

All workloads are restricted to H, X, CX, and measurement so that the
existing heterogeneous 1Q/2Q noise model remains unchanged.

Families:
- GHZ chain: sparse connected entanglement.
- GHZ star: high-degree logical interaction structure.
- Bell pairs: disconnected interaction components.
- Bernstein-Vazirani: algorithmic oracle with deterministic output.
- Deutsch-Jozsa balanced: algorithmic balanced-oracle structure.
- CNOT ring: cyclic/repeated interaction structure.
"""

from __future__ import annotations

from typing import Dict, Iterable

from qiskit import QuantumCircuit


def ghz_chain(n: int) -> QuantumCircuit:
    qc = QuantumCircuit(n, n)
    qc.h(0)
    for i in range(n - 1):
        qc.cx(i, i + 1)
    qc.measure(range(n), range(n))
    qc.name = f"ghz_chain_{n}"
    return qc


def ghz_star(n: int) -> QuantumCircuit:
    qc = QuantumCircuit(n, n)
    qc.h(0)
    for i in range(1, n):
        qc.cx(0, i)
    qc.measure(range(n), range(n))
    qc.name = f"ghz_star_{n}"
    return qc


def bell_pairs(n: int) -> QuantumCircuit:
    if n % 2 != 0:
        raise ValueError("Bell-pair workload requires an even number of qubits.")

    qc = QuantumCircuit(n, n)

    for i in range(0, n, 2):
        qc.h(i)
        qc.cx(i, i + 1)

    qc.measure(range(n), range(n))
    qc.name = f"bell_pairs_{n}"
    return qc


def bernstein_vazirani(
    n: int,
    hidden_string: str | None = None,
) -> QuantumCircuit:
    """
    Bernstein-Vazirani with n total qubits including the flag qubit.

    The flag is q[0]; input qubits are q[1:].
    A final H on the flag returns it to |1>, making the full measured
    output deterministic and directly compatible with the existing
    success metric.
    """
    if hidden_string is None:
        hidden_string = "".join(
            str((2 * i + 1) % 2) for i in range(n - 1)
        )

    if len(hidden_string) != n - 1:
        raise ValueError("hidden_string must have length n-1.")

    qc = QuantumCircuit(n, n)

    qc.x(0)
    qc.h(0)

    for i in range(1, n):
        qc.h(i)

    for i, bit in enumerate(hidden_string, start=1):
        if bit == "1":
            qc.cx(i, 0)

    # Return flag qubit to computational basis |1>.
    qc.h(0)

    for i in range(1, n):
        qc.h(i)

    qc.measure(range(n), range(n))
    qc.name = f"bernstein_vazirani_{n}"
    return qc


def deutsch_jozsa_balanced(
    n: int,
    mask: Iterable[int] | None = None,
) -> QuantumCircuit:
    """
    Balanced Deutsch-Jozsa oracle represented as a parity function.

    This keeps the workload within the H/X/CX gate family while providing
    an algorithmic balanced-oracle workload distinct in naming/purpose
    from BV. The mask controls which input bits participate in the oracle.
    """
    input_indices = list(range(1, n))

    if mask is None:
        # Use a nontrivial alternating subset.
        selected = [
            q for q in input_indices
            if (q % 2 == 1) or q == input_indices[-1]
        ]
    else:
        selected = list(mask)

    if not selected or any(q not in input_indices for q in selected):
        raise ValueError("mask must contain valid input-qubit indices.")

    qc = QuantumCircuit(n, n)

    qc.x(0)
    qc.h(0)

    for i in input_indices:
        qc.h(i)

    for q in selected:
        qc.cx(q, 0)

    qc.h(0)

    for i in input_indices:
        qc.h(i)

    qc.measure(range(n), range(n))
    qc.name = f"deutsch_jozsa_balanced_{n}"
    return qc


def cnot_ring(n: int) -> QuantumCircuit:
    """
    Cyclic CNOT workload.

    A GHZ-like preparation followed by a closing CNOT changes the second
    ideal basis state while preserving a compact ideal outcome support.
    """
    qc = QuantumCircuit(n, n)

    qc.h(0)

    for i in range(n - 1):
        qc.cx(i, i + 1)

    qc.cx(n - 1, 0)

    qc.measure(range(n), range(n))
    qc.name = f"cnot_ring_{n}"
    return qc


def get_extended_workloads() -> Dict[str, QuantumCircuit]:
    """Return the complete 12-circuit extended workload suite."""
    return {
        "ghz_chain_4": ghz_chain(4),
        "ghz_chain_6": ghz_chain(6),
        "ghz_star_4": ghz_star(4),
        "ghz_star_6": ghz_star(6),
        "bell_pairs_4": bell_pairs(4),
        "bell_pairs_6": bell_pairs(6),
        "bernstein_vazirani_4": bernstein_vazirani(4),
        "bernstein_vazirani_6": bernstein_vazirani(6),
        "deutsch_jozsa_balanced_4": deutsch_jozsa_balanced(4),
        "deutsch_jozsa_balanced_6": deutsch_jozsa_balanced(6),
        "cnot_ring_4": cnot_ring(4),
        "cnot_ring_6": cnot_ring(6),
    }
