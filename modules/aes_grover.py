"""Module 3: AES Quantum Attack — Grover's Algorithm.

Implements a genuine Qiskit + Qiskit Aer Grover unstructured search circuit
on an n-qubit search space, plus quantitative analysis of AES-128, AES-192,
and AES-256 under idealized query bounds and realistic fault-tolerant overheads.
"""

from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

from dataclasses import dataclass
import math
from typing import Dict

import matplotlib.pyplot as plt
import pandas as pd
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
import streamlit as st

from utils.charts import (
    CARD_BG,
    TEXT_COLOR,
    plot_grover_query_scaling,
    plot_measurement_histogram,
)
from utils.explanations import (
    render_educational_sections,
    render_interpretation_and_math,
    render_module_header,
)


@dataclass
class GroverSearchResult:
    n_qubits: int
    search_space_size: int
    target_bitstring: str
    iterations: int
    optimal_iterations: int
    shots: int
    circuit: QuantumCircuit
    transpiled_depth: int
    transpiled_gates: int
    counts: Dict[str, int]
    most_probable_state: str
    target_probability: float
    classical_random_prob: float
    theoretical_success_prob: float


def optimal_grover_iterations(n_qubits: int) -> int:
    """Return optimal Grover iteration count floor((pi/4) * sqrt(2^n))."""
    if n_qubits < 2:
        raise ValueError("n_qubits must be at least 2.")
    return max(1, math.floor((math.pi / 4.0) * math.sqrt(2 ** n_qubits)))


def theoretical_grover_probability(n_qubits: int, iterations: int) -> float:
    """Return exact analytical success probability sin^2((2k + 1) * theta)."""
    N = 2 ** n_qubits
    theta = math.asin(1.0 / math.sqrt(N))
    return math.sin((2 * iterations + 1) * theta) ** 2


def _append_grover_oracle(qc: QuantumCircuit, target_bitstring: str) -> None:
    """Append a phase-flip oracle marking |target_bitstring> (MSB-left bitstring)."""
    n = len(target_bitstring)
    # Qiskit bitstring index 0 is MSB (qubit n-1); index n-1 is LSB (qubit 0)
    zero_qubits = [q for q in range(n) if target_bitstring[n - 1 - q] == "0"]
    if zero_qubits:
        qc.x(zero_qubits)

    # Multi-controlled Z via H - MCX - H on target qubit n-1
    qc.h(n - 1)
    qc.mcx(list(range(n - 1)), n - 1)
    qc.h(n - 1)

    if zero_qubits:
        qc.x(zero_qubits)


def _append_grover_diffuser(qc: QuantumCircuit, n_qubits: int) -> None:
    """Append the Grover inversion-about-the-mean diffusion operator."""
    qubits = list(range(n_qubits))
    qc.h(qubits)
    qc.x(qubits)
    qc.h(n_qubits - 1)
    qc.mcx(list(range(n_qubits - 1)), n_qubits - 1)
    qc.h(n_qubits - 1)
    qc.x(qubits)
    qc.h(qubits)


def build_grover_circuit(target_bitstring: str, iterations: int | None = None) -> QuantumCircuit:
    """Construct a complete Grover search circuit for target_bitstring."""
    if not target_bitstring or any(ch not in ("0", "1") for ch in target_bitstring):
        raise ValueError("target_bitstring must be a non-empty binary string of '0' and '1'.")
    n = len(target_bitstring)
    if n < 2 or n > 6:
        raise ValueError("Search register size must be between 2 and 6 qubits.")

    k = optimal_grover_iterations(n) if iterations is None else iterations
    if k < 1 or k > 20:
        raise ValueError("Grover iterations must be between 1 and 20.")

    qc = QuantumCircuit(n, n)
    qc.h(range(n))
    for _ in range(k):
        qc.barrier()
        _append_grover_oracle(qc, target_bitstring)
        qc.barrier()
        _append_grover_diffuser(qc, n)
    qc.barrier()
    qc.measure(range(n), range(n))
    return qc


def run_grover_simulation(
    target_bitstring: str = "101",
    iterations: int | None = None,
    shots: int = 1024,
    seed: int = 42,
) -> GroverSearchResult:
    """Execute Grover's search circuit on Qiskit AerSimulator."""
    if shots < 64 or shots > 20000:
        raise ValueError("Shots must be between 64 and 20,000.")

    n = len(target_bitstring)
    opt_k = optimal_grover_iterations(n)
    k = opt_k if iterations is None else iterations

    qc = build_grover_circuit(target_bitstring=target_bitstring, iterations=k)
    simulator = AerSimulator()
    t_qc = transpile(qc, simulator, optimization_level=1)
    counts = simulator.run(t_qc, shots=shots, seed_simulator=seed).result().get_counts()

    total_shots = max(sum(counts.values()), 1)
    most_probable = max(counts.items(), key=lambda kv: kv[1])[0]
    target_prob = counts.get(target_bitstring, 0) / total_shots

    return GroverSearchResult(
        n_qubits=n,
        search_space_size=2 ** n,
        target_bitstring=target_bitstring,
        iterations=k,
        optimal_iterations=opt_k,
        shots=shots,
        circuit=qc,
        transpiled_depth=t_qc.depth(),
        transpiled_gates=sum(t_qc.count_ops().values()),
        counts=counts,
        most_probable_state=most_probable,
        target_probability=target_prob,
        classical_random_prob=1.0 / (2 ** n),
        theoretical_success_prob=theoretical_grover_probability(n, k),
    )


def _render_circuit_figure(qc: QuantumCircuit):
    """Draw Grover quantum circuit in dark theme."""
    fig, ax = plt.subplots(figsize=(11, 3.8))
    fig.patch.set_facecolor(CARD_BG)
    ax.set_facecolor(CARD_BG)
    qc.draw(
        output="mpl",
        ax=ax,
        fold=24,
        style={
            "backgroundcolor": CARD_BG,
            "textcolor": TEXT_COLOR,
            "linecolor": "#64748B",
            "gatetextcolor": "#0B1220",
            "subfontsize": 9,
            "fontsize": 10,
        },
    )
    fig.tight_layout()
    return fig


def render_module(aes_df: pd.DataFrame) -> None:
    """Render Module 3: AES Quantum Attack — Grover's Algorithm."""
    render_module_header(
        title="Module 3: AES Quantum Attack — Grover's Algorithm",
        subtitle="Demonstrate amplitude amplification on a small search space with Qiskit Aer, then evaluate why AES-256 resists practical quantum key search.",
        badge="GROVER'S SEARCH • QISKIT AER",
    )

    render_educational_sections(
        introduction=(
            "Unlike RSA, symmetric ciphers like AES have no algebraic trapdoor structure for Shor's algorithm to exploit. "
            "Instead, the strongest known generic quantum attack against AES is <strong>Grover's unstructured search algorithm</strong> (1996), "
            "which searches a space of <code>N = 2^k</code> candidate keys in <code>O(√N) = O(2^(k/2))</code> oracle queries."
        ),
        simple_explanation=(
            "Imagine looking for one marked key inside an unsorted pile of <code>N</code> keys. "
            "Classically, you check ~<code>N/2</code> keys on average. Grover's algorithm puts all keys into an equal superposition, "
            "flips the phase of the secret key using an <strong>oracle</strong>, and uses a <strong>diffusion operator</strong> (inversion about the mean) "
            "to boost the target key's probability so it pops out after ~<code>(π/4)√N</code> steps."
        ),
        technical_explanation=(
            "Each Grover iteration applies <code>G = D · O</code>, where the phase oracle <code>O|x⟩ = (-1)^f(x)|x⟩</code> marks the target key "
            "and the diffuser <code>D = H^⊗n (2|0⟩⟨0| - I) H^⊗n</code> reflects amplitudes about the uniform mean. "
            "For full AES, each oracle call must evaluate the complete reversible AES encryption circuit (10–14 rounds of GF(2^8) S-boxes), "
            "incurring massive T-gate depth and QEC overhead."
        ),
    )

    st.info(
        "**Important Reality Check:** Grover's quadratic speedup reduces idealized query count (e.g., AES-256 from `2^256` to `2^128` queries), "
        "NOT polynomial time. Because Grover's iterations are **inherently sequential** and each AES oracle requires thousands of logical qubits "
        "and tens of thousands of T-gates, **today's NISQ devices cannot break AES-128, AES-192, or AES-256**, and AES-256 remains post-quantum secure."
    )

    st.markdown("---")
    st.markdown("### 4. Input Section (Small-Scale Grover Key Search)")
    col_g1, col_g2, col_g3 = st.columns(3)
    with col_g1:
        n_qubits = st.slider(
            "Key-Space Qubits (n)",
            min_value=2,
            max_value=5,
            value=3,
            help="Search space size is N = 2^n (4 to 32 candidate states).",
            key="grover_n_qubits",
        )
    all_states = [format(i, f"0{n_qubits}b") for i in range(2 ** n_qubits)]
    default_idx = min(len(all_states) - 1, 5)  # e.g. '101' for n=3
    with col_g2:
        target_state = st.selectbox(
            f"Secret Target State (out of {2**n_qubits} states)",
            options=all_states,
            index=default_idx,
            key="grover_target_state",
        )
    opt_k = optimal_grover_iterations(n_qubits)
    with col_g3:
        iterations = st.slider(
            f"Grover Iterations (Optimal = {opt_k})",
            min_value=1,
            max_value=max(6, opt_k + 3),
            value=opt_k,
            help="Try increasing iterations past the optimum to observe amplitude over-rotation!",
            key="grover_iterations",
        )
    shots = st.select_slider(
        "AerSimulator Shots",
        options=[256, 512, 1024, 2048, 4096],
        value=1024,
        key="grover_shots",
    )

    st.markdown("### 5. Execute Grover Search Circuit")
    if st.button("Build & Simulate Grover Circuit", type="primary", key="run_grover_btn"):
        try:
            with st.spinner("Simulating Grover amplitude amplification on Qiskit Aer..."):
                g_res = run_grover_simulation(
                    target_bitstring=target_state,
                    iterations=int(iterations),
                    shots=int(shots),
                )
                st.session_state["grover_last_result"] = g_res
        except Exception as exc:
            st.error(f"Simulation error: {exc}")

    res: GroverSearchResult | None = st.session_state.get("grover_last_result")
    if res is not None:
        st.markdown("### 6. Actual Output (Qiskit Aer Simulation)")
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Search Space (N)", f"2^{res.n_qubits} = {res.search_space_size}")
        m2.metric("Most Probable State", res.most_probable_state)
        m3.metric(
            "Target Measured Prob",
            f"{res.target_probability * 100:.1f}%",
            delta=f"+{(res.target_probability - res.classical_random_prob) * 100:.1f}% vs random",
        )
        m4.metric("Analytical Expected", f"{res.theoretical_success_prob * 100:.1f}%")
        m5.metric("Transpiled Depth", str(res.transpiled_depth))

        fig_hist = plot_measurement_histogram(
            res.counts,
            title=f"Grover Measurement Histogram (n={res.n_qubits}, target='{res.target_bitstring}', k={res.iterations} iterations)",
            highlight_states=[res.target_bitstring],
            x_label="Candidate Key Bitstring",
        )
        st.plotly_chart(fig_hist, use_container_width=True)

        with st.expander("Quantum Circuit Visualization (Oracle + Diffuser)", expanded=True):
            try:
                circ_fig = _render_circuit_figure(res.circuit)
                st.pyplot(circ_fig, use_container_width=True)
                plt.close(circ_fig)
            except Exception as exc:
                st.code(str(res.circuit.draw(output="text")), language="text")
                st.caption(f"Rendered text circuit fallback ({exc}).")

        render_interpretation_and_math(
            interpretation=(
                f"Out of <strong>{res.search_space_size}</strong> equally likely states (classical single-guess baseline "
                f"<code>{res.classical_random_prob * 100:.1f}%</code>), <strong>{res.iterations}</strong> Grover iteration(s) "
                f"amplified target <code>|{res.target_bitstring}⟩</code> to <strong>{res.target_probability * 100:.1f}%</strong> "
                f"(closely matching the theoretical value <code>{res.theoretical_success_prob * 100:.1f}%</code>). "
                + (
                    "Notice that exceeding the optimal iteration count rotates the state vector past |target⟩, lowering accuracy!"
                    if res.iterations > res.optimal_iterations
                    else "At the optimal iteration count, a single measurement recovers the marked key with high probability."
                )
            ),
            math_markdown=(
                "In the 2D subspace spanned by the marked state $|\\omega\\rangle$ and uniform superposition $|s\\rangle$, "
                "each Grover step rotates the state angle by $2\\theta$, where $\\sin(\\theta) = 1/\\sqrt{N}$."
            ),
            math_latex=r"P_{\text{success}}(k) = \sin^2\!\big((2k+1)\theta\big), \qquad k_{\text{opt}} = \left\lfloor \frac{\pi}{4}\sqrt{N} \right\rfloor",
        )

    # ---------------- AES-128 / 192 / 256 INVESTIGATION ----------------
    st.markdown("---")
    st.markdown("### AES-128, AES-192 & AES-256: Query Complexity vs. Practical Quantum Overhead")
    st.plotly_chart(plot_grover_query_scaling(), use_container_width=True)

    aes_summary = pd.DataFrame(
        [
            {
                "Cipher": "AES-128",
                "Key Space": "2^128",
                "Classical Brute Force": "O(2^128) ops",
                "Ideal Grover Queries": "~(π/4)·2^64 ≈ 2^63.6",
                "NIST Security Category": "Category 1 (≥106–128 bits under MAXDEPTH)",
                "Post-Quantum Verdict": "Reduced margin; upgrade to AES-256 for long-term CNSA 2.0",
            },
            {
                "Cipher": "AES-192",
                "Key Space": "2^192",
                "Classical Brute Force": "O(2^192) ops",
                "Ideal Grover Queries": "~(π/4)·2^96 ≈ 2^95.6",
                "NIST Security Category": "Category 3",
                "Post-Quantum Verdict": "Strong quantum margin (>2^96 sequential ops)",
            },
            {
                "Cipher": "AES-256",
                "Key Space": "2^256",
                "Classical Brute Force": "O(2^256) ops",
                "Ideal Grover Queries": "~(π/4)·2^128 ≈ 2^127.6",
                "NIST Security Category": "Category 5 (Highest)",
                "Post-Quantum Verdict": "Quantum-Safe Standard (128-bit post-quantum security)",
            },
        ]
    )
    st.dataframe(aes_summary, use_container_width=True, hide_index=True)

    with st.expander("Published AES Grover Resource Estimates (Grassl et al. 2016, Jaques et al. 2020, NIST)", expanded=False):
        st.dataframe(
            aes_df[
                [
                    "target_cipher",
                    "short_citation",
                    "logical_qubits",
                    "qubit_scope",
                    "gate_count_description",
                    "hardware_assumptions",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )
